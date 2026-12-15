/** Pi Network SDK service for frontend integration */

interface PiPaymentCallbacks {
  onReadyForServerApproval: (paymentId: string) => void;
  onReadyForServerCompletion: (paymentId: string, txId: string) => void;
  onPaymentError: (error: Error) => void;
  onPaymentCancelled: () => void;
  onPaymentComplete: () => void;
}

interface PiPayment {
  amount: number;
  memo?: string;
  context: string;
  uuid: string;
}
interface PiAuthResult {
  accessToken: string;
  user: {
    uid: string;
    username: string;
  };
}

export class PiService {
  private isInitialized = false;
  private version = '2.0';

  constructor() {
    if (typeof window === 'undefined' || !window.Pi) {
      console.warn('Pi SDK not available');
    }
  }

  async initialize(): Promise<boolean> {
    if (typeof window === 'undefined' || !window.Pi) {
      return false;
    }

    try {
      await window.Pi.init({ version: this.version, sandbox: true });
      this.isInitialized = true;
      return true;
    } catch (error) {
      console.error('Failed to initialize Pi SDK:', error);
      return false;
    }
  }

async authenticate(
  scopes: string[] = ['username', 'payments']
): Promise<PiAuthResult> {
  if (!this.isInitialized) {
    const initialized = await this.initialize();

    if (!initialized) {
      throw new Error('Pi SDK initialization failed');
    }
  }

  if (typeof window === 'undefined' || !window.Pi) {
    throw new Error('Pi SDK not available');
  }

  return window.Pi.authenticate(scopes, (payment) => {
    console.warn('Incomplete Pi payment detected:', payment);
  });
}

  createPayment(
    payment: PiPayment,
    callbacks: PiPaymentCallbacks
  ): string | null {
    if (!this.isInitialized && typeof window !== 'undefined' && window.Pi) {
      window.Pi.init({ version: this.version, sandbox: true });
      this.isInitialized = true;
    }

    if (typeof window === 'undefined' || !window.Pi) {
      callbacks.onPaymentError(new Error('Pi SDK not available'));
      return null;
    }

    const wrappedCallbacks = {
      onReadyForServerApproval: callbacks.onReadyForServerApproval,
      onReadyForServerCompletion: callbacks.onReadyForServerCompletion,
      onPaymentError: callbacks.onPaymentError,
      onPaymentCancelled: callbacks.onPaymentCancelled,
      onPaymentComplete: callbacks.onPaymentComplete,
    };

    try {
      const paymentId = window.Pi.createPayment(payment, wrappedCallbacks);
      return paymentId;
    } catch (error) {
      callbacks.onPaymentError(error instanceof Error ? error : new Error('Failed to create payment'));
      return null;
    }
  }
}

declare global {
  interface Window {
    Pi?: {
      init: (options: { version: string; sandbox: boolean }) => Promise<void>;
      authenticate: (
  scopes: string[],
  onIncompletePaymentFound?: (payment: unknown) => void
) => Promise<PiAuthResult>;
      createPayment: (
        payment: PiPayment,
        callbacks: PiPaymentCallbacks
      ) => string;
    };
  }
}