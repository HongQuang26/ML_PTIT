window.MARKET_API_URL = ['localhost', '127.0.0.1', '[::1]'].includes(window.location.hostname)
  ? '' : 'https://residential-market-api.vercel.app';
