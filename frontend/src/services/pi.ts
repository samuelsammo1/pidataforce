/** Pi Network SDK service for Sandbox authentication. */

export interface PiAuthResult {
  accessToken: string;
  user: {
    uid: string;
    username: string;
  };
}

export class PiService {
  private isInitialized = false;
  private readonly version = '2.0';

  async initialize(): Promise<void> {
    if (typeof window === 'undefined' || !window.Pi) {
      throw new Error('Pi SDK not available. Open PiDataForce in Pi Browser.');
    }

    if (this.isInitialized) return;

    try {
      await window.Pi.init({ version: this.version, sandbox: false });
      this.isInitialized = true;
    } catch (error) {
      console.error('Failed to initialize Pi SDK:', error);
      throw new Error('Could not initialize Pi SDK. Confirm Pi Browser Sandbox is enabled.');
    }
  }

  async authenticate(scopes: string[] = ['username']): Promise<PiAuthResult> {
    await this.initialize();

    if (typeof window === 'undefined' || !window.Pi) {
      throw new Error('Pi SDK not available. Open PiDataForce in Pi Browser.');
    }

    return window.Pi.authenticate(scopes, (payment) => {
      console.warn('Incomplete Pi payment detected:', payment);
    });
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
    };
  }
}
