import axios from 'axios';
import { sendNotification } from '../../src/webhook/notification';

jest.mock('axios');
const mockedAxios = axios as jest.Mocked<typeof axios>;

describe('sendNotification', () => {
  const webhookUrl = 'https://partner.example.com/webhook';
  const payload = { orderId: '12345' };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('should fix the original bug – swallow timeout errors and allow pipeline to continue', async () => {
    const timeoutError = new Error('timeout of 5000ms exceeded');
    // Mimic axios timeout error shape
    (timeoutError as any).code = 'ECONNABORTED';
    mockedAxios.post.mockRejectedValueOnce(timeoutError);

    const consoleWarnSpy = jest.spyOn(console, 'warn').mockImplementation(() => {});

    await expect(sendNotification(webhookUrl, payload)).resolves.toBeUndefined();
    expect(consoleWarnSpy).toHaveBeenCalledWith(
      expect.stringContaining('Webhook notification timed out')
    );
    consoleWarnSpy.mockRestore();
  });

  it('should handle edge case X – successful webhook call resolves normally', async () => {
    mockedAxios.post.mockResolvedValueOnce({ status: 200, data: {} });

    await expect(sendNotification(webhookUrl, payload)).resolves.toBeUndefined();
    expect(mockedAxios.post).toHaveBeenCalledWith(webhookUrl, payload, { timeout: 5000 });
  });

  it('should not regress on Y – non‑timeout errors are re‑thrown', async () => {
    const otherError = new Error('Network unreachable');
    (otherError as any).code = 'ENETUNREACH';
    mockedAxios.post.mockRejectedValueOnce(otherError);

    await expect(sendNotification(webhookUrl, payload)).rejects.toThrow('Network unreachable');
    expect(mockedAxios.post).toHaveBeenCalledTimes(1);
  });

  it('should handle error case Z – swallow errors with name "TimeoutError"', async () => {
    const timeoutError = new Error('Request timed out');
    (timeoutError as any).name = 'TimeoutError';
    mockedAxios.post.mockRejectedValueOnce(timeoutError);

    const consoleWarnSpy = jest.spyOn(console, 'warn').mockImplementation(() => {});

    await expect(sendNotification(webhookUrl, payload)).resolves.toBeUndefined();
    expect(consoleWarnSpy).toHaveBeenCalledWith(
      expect.stringContaining('Webhook notification timed out')
    );
    consoleWarnSpy.mockRestore();
  });
});
