import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export const useThemeStore = create(
  persist(
    (set, get) => ({
      theme: 'dark',
      toggleTheme: () => {
        const next = get().theme === 'dark' ? 'light' : 'dark';
        document.documentElement.classList.remove('dark', 'light');
        document.documentElement.classList.add(next);
        set({ theme: next });
      },
      initTheme: () => {
        const current = get().theme;
        document.documentElement.classList.remove('dark', 'light');
        document.documentElement.classList.add(current);
      },
    }),
    { name: 'netwatch-theme' }
  )
);
