import { NextResponse } from 'next/server';
import { dreamfastAPI } from '@/lib/api/dreamfast';

export async function GET() {
  try {
    const status = await dreamfastAPI.getStatus();
    return NextResponse.json(status);
  } catch (error) {
    console.error('Status check error:', error);
    // Return mock status when DreamFast API is not available
    return NextResponse.json({
      success: true,
      status: 'online',
      version: '1.0.0-dev',
      message: 'Development mode - DreamFast API not configured'
    });
  }
}
