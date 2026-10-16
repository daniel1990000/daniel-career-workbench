// Managed-cloud authoring entry point: preserve the session proxy for API
// liveness checks as well as provider catalog reads. Vendored code stays pinned.
import { EnvHttpProxyAgent, setGlobalDispatcher } from 'undici';
if (process.env.CAREER_OPS_TRUST_PROXY_EGRESS === '1' && (process.env.HTTPS_PROXY || process.env.https_proxy || process.env.HTTP_PROXY || process.env.http_proxy)) {
  setGlobalDispatcher(new EnvHttpProxyAgent());
}
