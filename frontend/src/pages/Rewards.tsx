/** Rewards page. Pi payouts remain disabled until the task-claim and
 * creator-funded payout workflow is implemented and verified end to end.
 */

import React from 'react';

interface Reward {
  id: string;
  title: string;
  description: string;
  amount: number;
  status: 'pending' | 'processing' | 'approved' | 'paid' | 'cancelled' | 'expired';
  pi_txn_id?: string;
  created_at: string;
}

interface RewardsProps {
  rewards: Reward[];
  onRefresh: () => void;
}

export const Rewards: React.FC<RewardsProps> = ({ rewards }) => {
  return (
    <div className="rewards-page">
      <h1>Available Rewards</h1>
      <p role="status" className="mb-6 text-sm text-amber-700">
        Reward claiming and Pi payouts are not available yet. Do not send Pi to claim these listings.
      </p>
      <div className="rewards-grid">
        {rewards.map((reward) => (
          <div key={reward.id} className="reward-card">
            <h3>{reward.title}</h3>
            <p>{reward.description}</p>
            <div className="reward-amount">{reward.amount} Pi</div>
            <button
              type="button"
              disabled
              aria-disabled="true"
              className="claim-button disabled"
            >
              Claiming unavailable
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
