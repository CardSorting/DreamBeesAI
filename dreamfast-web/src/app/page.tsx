import { Suspense } from 'react';
import Layout from '@/components/layout/Layout';
import GeneratePage from '@/components/pages/GeneratePage';
import { LoadingSpinner } from '@/components/ui/LoadingSpinner';

export default function HomePage() {
  return (
    <Layout>
      <Suspense fallback={<LoadingSpinner />}>
        <GeneratePage />
      </Suspense>
    </Layout>
  );
}
