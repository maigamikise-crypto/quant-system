import { create } from 'zustand'

interface AppState {
  // Sidebar state
  sidebarCollapsed: boolean
  toggleSidebar: () => void

  // Global loading state
  globalLoading: boolean
  setGlobalLoading: (loading: boolean) => void

  // Notification state
  notification: {
    type: 'success' | 'error' | 'warning' | 'info'
    message: string
  } | null
  showNotification: (type: 'success' | 'error' | 'warning' | 'info', message: string) => void
  clearNotification: () => void
}

export const useAppStore = create<AppState>((set) => ({
  // Sidebar
  sidebarCollapsed: false,
  toggleSidebar: () =>
    set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),

  // Loading
  globalLoading: false,
  setGlobalLoading: (loading) => set({ globalLoading: loading }),

  // Notification
  notification: null,
  showNotification: (type, message) => set({ notification: { type, message } }),
  clearNotification: () => set({ notification: null }),
}))

// Backtest form state
interface BacktestFormState {
  tsCode: string
  strategyName: string
  startDate: string
  endDate: string
  initialCash: string
  parameters: Record<string, string | number>
  setTsCode: (code: string) => void
  setStrategyName: (name: string) => void
  setStartDate: (date: string) => void
  setEndDate: (date: string) => void
  setInitialCash: (cash: string) => void
  setParameters: (params: Record<string, string | number>) => void
  reset: () => void
}

const initialFormState = {
  tsCode: '',
  strategyName: '',
  startDate: '',
  endDate: '',
  initialCash: '1000000',
  parameters: {},
}

export const useBacktestFormStore = create<BacktestFormState>((set) => ({
  ...initialFormState,
  setTsCode: (tsCode) => set({ tsCode }),
  setStrategyName: (strategyName) => set({ strategyName }),
  setStartDate: (startDate) => set({ startDate }),
  setEndDate: (endDate) => set({ endDate }),
  setInitialCash: (initialCash) => set({ initialCash }),
  setParameters: (parameters) => set({ parameters }),
  reset: () => set(initialFormState),
}))