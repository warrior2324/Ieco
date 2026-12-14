/* I'ECO client portal: Supabase connection shared by login and portal pages.
   The publishable key is safe in the browser; all data access is enforced by row-level security. */
(function () {
  'use strict';
  var SUPABASE_URL = 'https://aaaztuoofxpjszksaqhz.supabase.co';
  var SUPABASE_KEY = 'sb_publishable_WeTh3Ii5AsKIwekkijAwjw_5J0X4ZPd';

  if (!window.supabase || !window.supabase.createClient) {
    console.error('[ieco] supabase-js failed to load');
    return;
  }
  var client = window.supabase.createClient(SUPABASE_URL, SUPABASE_KEY, {
    auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true, flowType: 'implicit' }
  });

  function pageUrl(name) {
    var local = location.protocol === 'file:' || /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
    return new URL(name + (local ? '.html' : ''), location.href.replace(/[^/]*$/, '')).href;
  }

  window.IECO = {
    sb: client,
    // Clean addresses (no .html) on the live site; .html when previewing locally.
    homeUrl: function () { return pageUrl('home'); },
    loginUrl: function () { return pageUrl('login'); },
    friendlyError: function (err) {
      var m = (err && (err.message || err.error_description || err)) + '';
      if (/rate limit|too many|security purposes/i.test(m)) return 'Too many requests. Please wait a minute and try again.';
      if (/expired|invalid/i.test(m) && /otp|token|code/i.test(m)) return 'That code is invalid or has expired. Request a new one.';
      if (/provider is not enabled|unsupported provider/i.test(m)) return 'Microsoft 365 sign-in is not enabled yet. Please use your email.';
      if (/Signups not allowed|saving new user|portal_access_denied|banned/i.test(m)) return 'This email is not registered for the client portal. Contact your relationship manager.';
      if (/fetch|network/i.test(m)) return 'Connection problem. Check your internet connection and try again.';
      return m || 'Something went wrong. Please try again.';
    }
  };
})();
