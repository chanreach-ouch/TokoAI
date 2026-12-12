"""Offline signed-APK remediation in a NEW test image; no original/runtime restart."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from scripts.pilot.runtime import ci_tools
from scripts.release.rehearsal import state_from


def main(state_path):
    state = state_from(state_path)
    root = Path(state["root"])
    if (
        state.get("tls_artifact")
        or shutil.disk_usage(root).free - 2 * 2**30 < 30 * 2**30
    ):
        raise RuntimeError("Fresh artifact and projected disk reserve required")
    context = root / "tls-remediation-source"
    receipt = json.loads((context / "download-receipt.json").read_text())
    if receipt["status"] != "DOWNLOADED_PENDING_APK_SIGNATURE_VERIFICATION":
        raise RuntimeError("Verified official inputs required")
    for p in receipt["packages"]:
        data = (context / "apks" / f"{p['package']}-3.5.9-r1.apk").read_bytes()
        if hashlib.sha256(data).hexdigest() != p["sha256"]:
            raise RuntimeError("APK input drift")
    Docker, _, owned, _, LABEL, _, allocation_guard, _ = ci_tools()
    docker = Docker("desktop-linux")
    allocation_guard(docker)
    base = state["artifact"]
    raw = json.loads(docker.call("image", "inspect", base["image"]))[0]
    if (
        base["tag"] not in raw["RepoTags"]
        or raw["Config"]["Labels"][LABEL] != state["run"]
    ):
        raise RuntimeError("Exact test base required")
    recipe = (
        "FROM "
        + base["tag"]
        + "\nUSER 0:0\nRUN --mount=type=bind,source=apks,target=/patch,readonly apk add --no-network --no-cache --upgrade /patch/libcrypto3-3.5.9-r1.apk /patch/libssl3-3.5.9-r1.apk\nUSER 10001:10001\n"
    )
    (context / "Dockerfile").write_text(recipe, encoding="utf-8")
    tag = "tokoai-batch10-" + state["run"][:12] + ":tls-candidate"
    with (context / "build-private.log").open("xb") as log:
        result = subprocess.run(
            [
                *docker.argv,
                "build",
                "--pull=false",
                "--network=none",
                "--label",
                LABEL + "=" + state["run"],
                "--label",
                "io.tokoai.batch=10",
                "--label",
                "io.tokoai.synthetic.only=true",
                "-t",
                tag,
                str(context),
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=120,
        )
    if result.returncode:
        raise RuntimeError(
            "Signed offline APK build failed; no fallback/untrusted packages"
        )
    image = json.loads(docker.call("image", "inspect", tag))[0]
    if (
        image["RootFS"]["Layers"][: len(raw["RootFS"]["Layers"])]
        != raw["RootFS"]["Layers"]
        or image["Config"]["User"] != "10001:10001"
    ):
        raise RuntimeError("Unexpected image chain/user")
    state["tls_artifact"] = {
        "image": image["Id"],
        "tag": tag,
        "base": base["image"],
        "recipe_sha256": hashlib.sha256(recipe.encode()).hexdigest(),
        "packages": receipt["packages"],
        "status": "TEST_ONLY_NOT_ADOPTED",
    }
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    program = r"""import asyncio,hashlib,json,ssl,subprocess
from pathlib import Path
from datetime import datetime,timedelta,timezone
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import rsa
manifest=json.loads(Path('/manifest.json').read_text())
for name,digest in manifest.items():assert hashlib.sha256((Path('/app')/name).read_bytes()).hexdigest()==digest
installed={}
for block in Path('/lib/apk/db/installed').read_text().split('\n\n'):
 fields=dict(line.split(':',1) for line in block.splitlines() if ':' in line)
 if 'P' in fields and 'V' in fields:installed[fields['P']]=fields['V']
assert installed['libcrypto3']==installed['libssl3']=='3.5.9-r1'
packages='\n'.join(name+'-'+installed[name] for name in ['libcrypto3','libssl3'])
key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'synthetic release TLS')]);now=datetime.now(timezone.utc)
cert=x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-timedelta(minutes=1)).not_valid_after(now+timedelta(hours=1)).add_extension(x509.BasicConstraints(ca=True,path_length=None),critical=True).add_extension(x509.SubjectAlternativeName([x509.DNSName('release.example.invalid')]),critical=False).sign(key,hashes.SHA256())
Path('/tmp/test-key.pem').write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
Path('/tmp/test-ca.pem').write_bytes(cert.public_bytes(serialization.Encoding.PEM))
server_context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);server_context.load_cert_chain('/tmp/test-ca.pem','/tmp/test-key.pem')
from app.config import settings
settings.DATABASE_URL='postgresql+asyncpg://fake:fake@127.0.0.1:1/unused?ssl=verify-full';settings.DATABASE_TLS_CA_FILE=Path('/tmp/test-ca.pem')
from app.core.transport import database_options
_,options=database_options(settings);client_context=options['ssl']
assert client_context.check_hostname and client_context.verify_mode==ssl.CERT_REQUIRED
async def main():
 async def reply(reader,writer):
  writer.write(b'proof');await writer.drain();writer.close()
 server=await asyncio.start_server(reply,'127.0.0.1',0,ssl=server_context)
 async with server:
  port=server.sockets[0].getsockname()[1]
  reader,writer=await asyncio.open_connection('127.0.0.1',port,ssl=client_context,server_hostname='release.example.invalid');assert await reader.read()==b'proof';writer.close();await writer.wait_closed()
  try:await asyncio.open_connection('127.0.0.1',port,ssl=client_context,server_hostname='foreign.example.invalid')
  except ssl.SSLCertVerificationError:pass
  else:raise RuntimeError('Wrong TLS hostname accepted')
 import asyncpg,bcrypt,sqlalchemy,httpx
 from app.main import app
 async with app.router.lifespan_context(app):
  async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://synthetic') as api:
   assert (await api.get('/health/live')).status_code==200
   assert (await api.get('/health/ready')).status_code==503
 print(json.dumps({'status':'PASS','signed_apk_install':True,'installed_packages':packages.splitlines(),'source_files_verified':len(manifest),'native_imports':True,'verified_tls_handshake':True,'wrong_hostname_rejected':True,'isolated_app_liveness':200,'missing_dependencies_fail_closed':503,'no_live_provider_requests':True}))
asyncio.run(main())
"""
    cid = (
        docker.call(
            "create",
            "--name",
            "tokoai-batch10-" + state["run"][:12] + "-tls-smoke",
            "--label",
            LABEL + "=" + state["run"],
            "--label",
            "io.tokoai.batch=10",
            "--label",
            "io.tokoai.synthetic.only=true",
            "--restart=no",
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true",
            "--log-driver=none",
            "--memory=768m",
            "--pids-limit=128",
            "--tmpfs",
            "/tmp:rw,nosuid,nodev,mode=1777,size=134217728",
            "--mount",
            "type=bind,src="
            + str(root / "source-artifact-2/source-manifest.json")
            + ",dst=/manifest.json,readonly",
            "--env-file",
            str(root / "runner.env"),
            "--workdir",
            "/app",
            image["Id"],
            "python",
            "-B",
            "-c",
            program,
        )
        .decode()
        .strip()
    )
    state["tls_smoke_container"] = cid
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    owned(docker, state, cid)
    with (context / "smoke-private.log").open("xb") as log:
        result = subprocess.run(
            [*docker.argv, "start", "-a", cid],
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=60,
        )
    current = owned(docker, state, cid)
    outcome = {
        **state["tls_artifact"],
        "smoke_exit": current["State"]["ExitCode"],
        "command_exit": result.returncode,
        "running": current["State"]["Running"],
        "scope": "Signed OpenSSL patch/native/actual local TLS checks on network-none test image only; no production adoption or original operation",
    }
    (context / "receipt.json").write_text(
        json.dumps(outcome, indent=2), encoding="utf-8"
    )
    if result.returncode or current["State"]["ExitCode"] or current["State"]["Running"]:
        raise RuntimeError("Retained TLS smoke failure")
    print(json.dumps(outcome), flush=True)


def verify_again(state_path):
    import ast

    state = state_from(state_path)
    root = Path(state["root"])
    context = root / "tls-remediation-source"
    Docker, _, owned, _, LABEL, *_ = ci_tools()
    docker = Docker("desktop-linux")
    old = owned(docker, state, state["tls_smoke_container"])
    if old["State"]["Running"]:
        raise RuntimeError("Prior probe still active")
    node = next(
        n
        for n in ast.walk(ast.parse(Path(__file__).read_text()))
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "program" for t in n.targets)
    )
    program = ast.literal_eval(node.value)
    compile(program, "<tls-probe>", "exec")
    attempt = 2 + len(state.get("tls_smoke_history", []))
    if attempt > 5:
        raise RuntimeError("Bounded probe attempts exhausted")
    cid = (
        docker.call(
            "create",
            "--name",
            "tokoai-batch10-" + state["run"][:12] + f"-tls-smoke-{attempt}",
            "--label",
            LABEL + "=" + state["run"],
            "--label",
            "io.tokoai.batch=10",
            "--label",
            "io.tokoai.synthetic.only=true",
            "--restart=no",
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true",
            "--log-driver=none",
            "--memory=768m",
            "--pids-limit=128",
            "--tmpfs",
            "/tmp:rw,nosuid,nodev,mode=1777,size=134217728",
            "--mount",
            "type=bind,src="
            + str(root / "source-artifact-2/source-manifest.json")
            + ",dst=/manifest.json,readonly",
            "--env-file",
            str(root / "runner.env"),
            "--workdir",
            "/app",
            state["tls_artifact"]["image"],
            "python",
            "-B",
            "-c",
            program,
        )
        .decode()
        .strip()
    )
    state.setdefault("tls_smoke_history", []).append(state["tls_smoke_container"])
    state["tls_smoke_container"] = cid
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    owned(docker, state, cid)
    with (context / f"smoke{attempt}-private.log").open("xb") as log:
        run = subprocess.run(
            [*docker.argv, "start", "-a", cid],
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=60,
        )
    current = owned(docker, state, cid)
    result = {
        **state["tls_artifact"],
        "smoke_exit": current["State"]["ExitCode"],
        "command_exit": run.returncode,
        "running": current["State"]["Running"],
        "probe_uses_installed_apk_inventory": True,
        "scope": "Exact source hashes, native imports, real verified TLS/wrong-host rejection and fail-closed ASGI startup; network-none synthetic only",
    }
    (context / f"receipt{attempt}.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8"
    )
    if run.returncode or current["State"]["ExitCode"] or current["State"]["Running"]:
        raise RuntimeError("Retained TLS probe failure")
    state["tls_smoke_receipt"] = f"receipt{attempt}.json"
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    verify_again(args.state) if args.verify_only else main(args.state)
