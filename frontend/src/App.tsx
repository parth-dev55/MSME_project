import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { DemoWorkspaceProvider } from '@/context/DemoWorkspaceContext';
import { AppRouter } from '@/routes/AppRouter';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <DemoWorkspaceProvider>
        <AppRouter />
      </DemoWorkspaceProvider>
    </QueryClientProvider>
  );
}

export default App;
