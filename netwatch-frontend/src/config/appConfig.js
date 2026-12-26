export const appConfig = {
  appName: 'NetWatch',
  tagline: 'Monitor. Analyze. Protect. Control.',
  apiBaseUrl: import.meta.env.VITE_API_URL || '/api/v1',
  socketUrl: import.meta.env.VITE_SOCKET_URL || '/',
};
