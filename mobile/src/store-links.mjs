const packages = new Set(['com.gyoseishoshipass.app', 'com.shihoshoshipass.app']);

// Only the related-app button uses this path. Ordinary document links keep openExternal.
export async function openRelatedPlayPage(href, {native, platform, plugin, openExternal}) {
  const url = new URL(href);
  if (url.protocol !== 'https:' || url.hostname !== 'play.google.com' || url.port ||
      url.username || url.password || url.hash || url.pathname !== '/store/apps/details' ||
      !packages.has(url.searchParams.get('id'))) throw Error('Invalid related app page');
  if (native && platform === 'android') {
    return plugin.open({packageId:url.searchParams.get('id'), referrer:url.searchParams.get('referrer') || ''});
  }
  return openExternal(url.href);
}
