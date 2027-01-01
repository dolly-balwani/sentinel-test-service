import axios from 'axios';

export interface Order {
  id: string;
  amount: number;
}

export async function notifyPartner(order: Order): Promise<void> {
  const webhookUrl = process.env.PARTNER_WEBHOOK_URL;
  if (!webhookUrl) {
    throw new Error('Partner webhook URL not configured');
  }

  const payload = {
    orderId: order.id,
    amount: order.amount,
  };

  // Send webhook notification
  try {
    await axios.post(webhookUrl, payload, { timeout: 5000 });
  } catch (error: any) {
    if (error.code === 'ECONNABORTED' || error.name === 'TimeoutError') {
      console.warn(`Webhook notification timed out: ${error.message}`);
      // Swallow timeout to allow order pipeline to continue
    } else {
      throw error;
    }
  }
}
