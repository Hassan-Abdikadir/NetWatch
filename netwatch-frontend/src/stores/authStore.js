import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export const useAuthStore = create(
  persist(
    (set, get) => ({
      user: null,
      accessToken: null,
      refreshToken: null,
      isAuthenticated: false,

      setAuth: ({ user, access_token, refresh_token }) =>
        set({
          user,
          accessToken: access_token,
          refreshToken: refresh_token,
          isAuthenticated: true,
        }),

      setUser: (user) => set({ user }),

      logout: () =>
        set({
          user: null,
          accessToken: null,
          refreshToken: null,
          isAuthenticated: false,
        }),

      hasPermission: (perm) => {
        const perms = get().user?.role?.permissions || [];
        if (perms.includes('*')) return true;
        if (perms.includes(perm)) return true;
        const mod = perm.split(':')[0];
        return perms.includes(`${mod}:*`);
      },
    }),
    {
      name: 'netwatch-auth',
    }
  )
);
