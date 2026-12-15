import React, { useState } from 'react';
import { Rewards } from './pages/Rewards';

export const App: React.FC = () => {
  const [rewards, setRewards] = useState([
    {
      id: 'reward-1',
      title: 'Data Labeling Reward',
      description: 'Complete data labeling tasks to earn Pi Network rewards.',
      amount: 3.14,
      status: 'pending' as const,
      created_at: new Date().toISOString(),
    },
    {
      id: 'reward-2',
      title: 'Data Validation Task',
      description: 'Validate dataset entries for high quality machine learning models.',
      amount: 5.0,
      status: 'pending' as const,
      created_at: new Date().toISOString(),
    },
  ]);

  const handleRefresh = () => {
    // Refresh rewards logic
    console.log('Refreshing rewards...');
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <header className="max-w-7xl mx-auto mb-8">
        <h1 className="text-3xl font-bold text-gray-900">PiDataForce Marketplace</h1>
        <p className="text-gray-600">Earn Pi Network tokens by completing data engineering tasks</p>
      </header>
      <main className="max-w-7xl mx-auto">
        <Rewards rewards={rewards} onRefresh={handleRefresh} />
      </main>
    </div>
  );
};

export default App;