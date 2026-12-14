import axios from 'axios';

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1',
  timeout: 15000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

let csrfToken = '', sessionId = '';
export function setBrowserSession(csrf: string, identity: string) { csrfToken = csrf; sessionId = identity; }
export function browserCsrf() { return csrfToken; }

api.interceptors.request.use(
  (config) => {
    const approved = new URL(api.defaults.baseURL!);
    const target = new URL(config.url || '', config.baseURL || approved.href);
    if (target.origin !== approved.origin || target.username || target.password) {
      return Promise.reject(new Error('Refusing an API request outside the configured origin'));
    }
    if (sessionId) config.headers['X-Session-ID'] = sessionId;
    if (csrfToken && !['get','head','options'].includes((config.method || 'get').toLowerCase())) {
      config.headers['X-CSRF-Token'] = csrfToken;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle 401s globally
api.interceptors.response.use(
  response => {
    const requested = response.config.headers?.['X-Session-ID'];
    if (requested && requested !== sessionId) return Promise.reject(new Error('Session changed during request'));
    return response;
  },
  (error) => {
    const requested = error.config?.headers?.['X-Session-ID'];
    if (requested && requested !== sessionId) return Promise.reject(error);
    if (error.response?.status === 401) {
      if (typeof window !== 'undefined') {
        setBrowserSession('', '');
        window.dispatchEvent(new Event('tokoai-session-invalid'));
        // Redirect to login if needed
        if (!['/auth/session','/auth/browser-login','/auth/login','/auth/register','/auth/forgot-password','/auth/reset-password','/auth/verify-email/confirm'].includes(error.config?.url)) {
          window.location.href = new URL('/login', window.location.origin).href;
        }
      }
    }
    return Promise.reject(error);
  }
);

export default api;
