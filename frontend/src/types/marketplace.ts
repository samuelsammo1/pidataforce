/** TypeScript type definitions for Pi payment requests and responses */

export interface PiPaymentApproveRequest {
  payment_id: string;
  reward_id: string;
}

export interface PiPaymentApproveResponse {
  approved: boolean;
  pi_txn_id: string | null;
  status: string;
}

export interface PiPaymentCompleteRequest {
  payment_id: string;
  tx_id: string;
  reward_id: string;
}

export interface PiPaymentCompleteResponse {
  completed: boolean;
  status: string;
}

export interface PiPaymentState {
  status: 'idle' | 'processing' | 'approving' | 'completing' | 'approved' | 'completed' | 'error';
  paymentId?: string;
  rewardId?: string;
  error?: string;
}

export interface PaymentCallbacks {
  onReadyForServerApproval: (paymentId: string) => void;
  onReadyForServerCompletion: (paymentId: string, txId: string) => void;
  onPaymentError: (error: Error) => void;
  onPaymentCancelled: () => void;
  onPaymentComplete: () => void;
}

export interface PiPayment {
  amount: number;
  memo?: string;
  context: string;
  uuid: string;
}