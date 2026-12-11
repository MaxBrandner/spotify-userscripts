// ==UserScript==
// @name         Spotify Web: Number keys jump within the song
// @namespace    spotify-number-seek
// @version      2026.12.11
// @description  Press 0-9 in the Spotify web player to jump to 0-90% of the current song, like on YouTube.
// @author       MaxBrandner
// @license      MIT
// @match        https://open.spotify.com/*
// @icon         https://open.spotifycdn.com/cdn/images/favicon32.b64ecc03.png
// @run-at       document-idle
// @grant        none
// ==/UserScript==

(function () {
  'use strict';

  const NON_TEXT_INPUTS = new Set([
    'button', 'checkbox', 'color', 'file', 'image', 'radio', 'range', 'reset', 'submit',
  ]);

  function acceptsText(element) {
    if (!(element instanceof Element)) return false;
    if (element.isContentEditable) return true;
    if (element.tagName === 'TEXTAREA') return true;
    return element.tagName === 'INPUT' && !NON_TEXT_INPUTS.has(element.type);
  }

  // Spotify's own player object, reachable through React. The media element
  // is never added to the page, so this is the only way to seek directly.
  let playerAPI = null;
  let nextLookup = 0;
  function findPlayerAPI() {
    if (playerAPI || Date.now() < nextLookup) return playerAPI;
    nextLookup = Date.now() + 5000;
    const el = document.querySelector('#main');
    // Firefox hides the page's own properties from sandboxed userscripts.
    const root = el && (el.wrappedJSObject || el);
    const key = root && Object.keys(root).find((k) => k.startsWith('__reactContainer'));
    const stack = key ? [root[key]] : [];
    while (stack.length) {
      const fiber = stack.pop();
      if (!fiber) continue;
      const api = fiber.memoizedProps && fiber.memoizedProps.playerAPI;
      if (api && typeof api.getState === 'function' && typeof api.seekTo === 'function') return (playerAPI = api);
      stack.push(fiber.sibling, fiber.child);
    }
    return null;
  }

  // Capture phase on window, so the page cannot swallow the key first.
  // Shift stays allowed: on some layouts (e.g. French) digits need Shift.
  window.addEventListener('keydown', (event) => {
    if (event.isComposing || event.repeat) return;
    if (!/^[0-9]$/.test(event.key) || event.ctrlKey || event.metaKey || event.altKey) return;
    if (acceptsText(event.target)) return;

    const api = findPlayerAPI();
    if (!api) return;
    let state;
    try {
      state = api.getState();
    } catch (err) {
      return;
    }
    // Ads cannot be seeked; Spotify says so in the restrictions.
    if (!state || !(state.duration > 0)) return;
    if (state.restrictions && state.restrictions.canSeek === false) return;

    event.preventDefault();
    event.stopPropagation();
    api.seekTo(Math.floor((state.duration * Number(event.key)) / 10));
  }, true);
})();
