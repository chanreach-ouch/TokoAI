// Loaded only for synthetic validation, including inherited Node subprocesses.
'use strict';
const net = require('node:net');
const dns = require('node:dns');
if (process.env.TOKOAI_CI_NETWORK === '1') {
  const allowed = new Set(['127.0.0.1', '::1', 'localhost']);
  const deny = host => {
    if (host !== undefined && !allowed.has(host)) throw new Error('Synthetic validation denied external network');
  };
  const connect = net.Socket.prototype.connect;
  net.Socket.prototype.connect = function (...args) {
    // Node normalizes connect arguments into an array internally too.
    const first = Array.isArray(args[0]) ? args[0] : args;
    const options = first[0];
    if (options && typeof options === 'object' && !options.path) deny(options.host || options.hostname);
    else if (typeof options === 'number') deny(typeof first[1] === 'string' ? first[1] : undefined);
    return connect.apply(this, args);
  };
  const lookup = dns.lookup;
  dns.lookup = function (host, ...args) { deny(host); return lookup.call(this, host, ...args); };
  const promiseLookup = dns.promises.lookup;
  dns.promises.lookup = async function (host, ...args) { deny(host); return promiseLookup.call(this, host, ...args); };
}
