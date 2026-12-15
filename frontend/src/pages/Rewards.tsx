/** Rewards page with Pi Network U2A payment integration */

import React, { useState, useEffect, useCallback } from 'react';
import { PiService } from '../services/pi';
import { apiClient } from '../api/client';
import { PiPaymentState, PiPayment } from '../types/marketplace';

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

export const Rewards: React.FC<RewardsProps> = ({ rewards, onRefresh }) => {
  const [paymentStates, setPaymentStates] = useState<Record<string, PiPaymentState>>({});
  const [piService] = useState(() => new PiService());

  const canClaimReward = useCallback((reward: Reward): boolean => {
    if (reward.status !== 'pending') return false;

    const paymentState = paymentStates[reward.id];
    return !['approving', 'completing'].includes(paymentState?.status || 'idle');
  }, [paymentStates]);

  const handleClaimReward = async (reward: Reward) => {
    try {
      // Request payment from backend
      const requestResponse = await apiClient.post<{ transaction_id: string; status: string }>(
        '/v1/payments/pi/request',
        { reward_id: reward.id, amount: reward.amount }
      );

      const transactionId = requestResponse.data.transaction_id;

      // Update payment state
      setPaymentStates(prev => ({
        ...prev,
        [reward.id]: { status: 'processing', paymentId: transactionId, rewardId: reward.id }
      }));

      // Initialize Pi SDK
      await piService.authenticate(['username', 'payments']);

      // Create Pi payment
      const payment: PiPayment = {
        amount: reward.amount,
        memo: `Reward: ${reward.title}`,
        context: `reward_${reward.id}`,
        uuid: crypto.randomUUID(),
      };

      // Create Pi payment with callbacks
      // Note: Pi SDK callbacks only pass paymentId and txId, not rewardId
      // We use closure scope to capture rewardId from the outer scope
      const piPaymentId = piService.createPayment(payment, {
        onReadyForServerApproval: async (piSdkPaymentId: string) => {
          // Pi SDK passes paymentId, we use rewardId from closure scope
          setPaymentStates(prev => ({
            ...prev,
            [reward.id]: { status: 'approving', paymentId: piSdkPaymentId, rewardId: reward.id }
          }));

          // Call backend to approve the payment
          const approvalResponse = await apiClient.post(
            `/v1/payments/${piSdkPaymentId}/approve`,
            { reward_id: reward.id }
          );

          if (approvalResponse.data.approved) {
            setPaymentStates(prev => ({
              ...prev,
              [reward.id]: { status: 'approved', paymentId: piSdkPaymentId, rewardId: reward.id }
            }));
          } else {
            setPaymentStates(prev => ({
              ...prev,
              [reward.id]: { status: 'error', paymentId: piSdkPaymentId, rewardId: reward.id, error: approvalResponse.data.error }
            }));
          }
        },

        onReadyForServerCompletion: async (piSdkPaymentId: string, txId: string) => {
          // Pi SDK passes paymentId and txId, we use rewardId from closure scope
          setPaymentStates(prev => ({
            ...prev,
            [reward.id]: { status: 'completing', paymentId: piSdkPaymentId, rewardId: reward.id }
          }));

          // Call backend to complete the payment
          const completionResponse = await apiClient.post(
            `/v1/payments/${piSdkPaymentId}/complete`,
            { reward_id: reward.id, tx_id: txId }
          );

          if (completionResponse.data.completed) {
            setPaymentStates(prev => ({
              ...prev,
              [reward.id]: { status: 'completed', paymentId: piSdkPaymentId, rewardId: reward.id }
            }));
            onRefresh();
          } else {
            setPaymentStates(prev => ({
              ...prev,
              [reward.id]: { status: 'error', paymentId: piSdkPaymentId, rewardId: reward.id, error: completionResponse.data.error }
            }));
          }
        },

        onPaymentError: (error: Error) => {
          setPaymentStates(prev => ({
            ...prev,
            [reward.id]: { status: 'error', rewardId: reward.id, error: error.message }
          }));
        },

        onPaymentCancelled: () => {
          setPaymentStates(prev => ({
            ...prev,
            [reward.id]: { status: 'idle', rewardId: reward.id }
          }));
        },

        onPaymentComplete: () => {
          setPaymentStates(prev => ({
            ...prev,
            [reward.id]: { status: 'completed', rewardId: reward.id }
          }));
        },
      });

    } catch (error) {
      console.error('Error claiming reward:', error);
      setPaymentStates(prev => ({
        ...prev,
        [reward.id]: {
          status: 'error',
          rewardId: reward.id,
          error: error instanceof Error ? error.message : 'Failed to claim reward'
        }
      }));
    }
  };

  return (
    <div className="rewards-page">
      <h1>Available Rewards</h1>
      <div className="rewards-grid">
        {rewards.map((reward) => (
          <div key={reward.id} className="reward-card">
            <h3>{reward.title}</h3>
            <p>{reward.description}</p>
            <div className="reward-amount">{reward.amount} Pi</div>

            <button
              onClick={() => handleClaimReward(reward)}
              disabled={!canClaimReward(reward)}
              className={`claim-button ${canClaimReward(reward) ? 'active' : 'disabled'}`}
            >
              {canClaimReward(reward) ? 'Claim Reward' : 'Cannot Claim'}
            </button>

            {paymentStates[reward.id] && (
              <div className={`payment-status ${paymentStates[reward.id].status}`}>
                {paymentStates[reward.id].status === 'approving' && 'Approving payment...'}
                {paymentStates[reward.id].status === 'completing' && 'Completing payment...'}
                {paymentStates[reward.id].status === 'completed' && 'Payment completed!'}
                {paymentStates[reward.id].status === 'error' && `Error: ${paymentStates[reward.id].error}`}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};