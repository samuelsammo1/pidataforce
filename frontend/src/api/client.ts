
/** API clients for PiDataForce authentication and marketplace operations */

import axios from 'axios';
import {
  PiPaymentApproveRequest,
  PiPaymentApproveResponse,
  PiPaymentCompleteRequest,
  PiPaymentCompleteResponse,
} from '../types/marketplace';

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\\/$/, '');

// Used for public requests, including initial Pi authentication.
export const publicApiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
});

// Used for authenticated marketplace requests.
export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
});

apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

export interface BackendAuthResponse {
  access_token: string;
  token_type: string;
  user_id: string;
  pi_uid: string;
  username: string | null;
}

export const verifyPiLogin = async (
  piAccessToken: string
): Promise<BackendAuthResponse> => {
  const response = await publicApiClient.post<BackendAuthResponse>(
    '/v1/auth/verify',
    { access_token: piAccessToken }
  );

  localStorage.setItem('access_token', response.data.access_token);

  return response.data;
};

export const logout = (): void => {
  localStorage.removeItem('access_token');
};

export const approvePiPayment = async (
  paymentId: string,
  rewardId: string
): Promise<PiPaymentApproveResponse> => {
  const payload: PiPaymentApproveRequest = {
    payment_id: paymentId,
    reward_id: rewardId,
  };

  const response = await apiClient.post<PiPaymentApproveResponse>(
    `/v1/payments/${paymentId}/approve`,
    payload
  );

  return response.data;
};

export const completePiPayment = async (
  paymentId: string,
  txId: string,
  rewardId: string
): Promise<PiPaymentCompleteResponse> => {
  const payload: PiPaymentCompleteRequest = {
    payment_id: paymentId,
    tx_id: txId,
    reward_id: rewardId,
  };

  const response = await apiClient.post<PiPaymentCompleteResponse>(
    `/v1/payments/${paymentId}/complete`,
    payload
  );

  return response.data;
};

export const requestPiPayment = async (
  amount: number,
  rewardId: string,
  memo?: string
): Promise<{ transaction_id: string; status: string }> => {
  const response = await apiClient.post<{
    transaction_id: string;
    status: string;
  }>('/v1/payments/pi/request', {
    amount,
    reward_id: rewardId,
    memo,
  });

  return response.data;
};
