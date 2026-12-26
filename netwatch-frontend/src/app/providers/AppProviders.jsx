import { useEffect } from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Toaster, toast } from 'sonner';
import { useThemeStore } from '../../stores/themeStore';
import { useAuthStore } from '../../stores/authStore';
import { connectSocket, disconnectSocket } from '../../services/socket/socketClient';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 15000,
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

export function AppProviders({ children }) {
  const initTheme = useThemeStore((s) => s.initTheme);
  const accessToken = useAuthStore((s) => s.accessToken);

  useEffect(() => {
    initTheme();
  }, [initTheme]);

  useEffect(() => {
    if (!accessToken) {
      disconnectSocket();
      return;
    }
    const sock = connectSocket(accessToken);
    sock.on('alert.created', (data) => {
      toast.warning(data.title || 'New Alert Triggered', {
        description: `Severity: ${data.severity?.toUpperCase()}`,
      });
      queryClient.invalidateQueries({ queryKey: ['alerts'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
    });
    sock.on('device.status.changed', () => {
      queryClient.invalidateQueries({ queryKey: ['devices'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
      queryClient.invalidateQueries({ queryKey: ['topology'] });
    });
    sock.on('device.metrics.updated', () => {
      queryClient.invalidateQueries({ queryKey: ['devices'] });
    });
    return () => {
      sock.off('alert.created');
      sock.off('device.status.changed');
      sock.off('device.metrics.updated');
    };
  }, [accessToken]);

  return (
    <QueryClientProvider client={queryClient}>
      {children}
      <Toaster richColors position="top-right" theme="dark" />
    </QueryClientProvider>
  );
}
