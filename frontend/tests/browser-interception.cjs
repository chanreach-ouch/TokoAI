'use strict';
// Chrome can cancel an intercepted request while a document is navigating.
// Accept an invalid handle only when Network.loadingFailed confirms cancellation.
async function confirmedCancellation(error, networkId, canceled, navigation = {}) {
  if (!/^Invalid InterceptionId\.?$/.test(error.message)) return false;
  if (!networkId && !navigation.previousLoader) return false;
  const deadline = Date.now() + 500;
  do {
    if (networkId && canceled.has(networkId)) return true;
    // Some paused requests (notably preflights) have no Network.requestId.
    // A replacement loader for that exact frame proves its old document is gone.
    const current = navigation.currentLoader?.();
    if (navigation.previousLoader && current && current !== navigation.previousLoader) return true;
    await new Promise(resolve => setTimeout(resolve, 10));
  } while (Date.now() < deadline);
  return false;
}
module.exports = { confirmedCancellation };
