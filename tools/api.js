// 复刻 App 的 API 客户端签名 + AES 解密，用来取站点设置 / OTA 信息
const crypto = require('crypto');
const COS_KEY = 'CosAppMakeBigMoneyCosplayAPPContent';
const AES_KEY = crypto.createHash('md5').update(COS_KEY).digest('hex'); // 32 chars -> utf8 bytes
const BASE = process.env.API_BASE || 'https://api.cosa-ddc.com/api/app/v1';
const DEVICE = '11111111-2222-4333-8444-555555555555';

function decrypt(b64) {
  const d = crypto.createDecipheriv('aes-256-ecb', Buffer.from(AES_KEY, 'utf8'), null);
  d.setAutoPadding(true);
  return Buffer.concat([d.update(Buffer.from(b64, 'base64')), d.final()]).toString('utf8');
}

async function getJson(path) {
  const ts = Math.floor(Date.now() / 1000);
  const res = await fetch(BASE + path, {
    headers: {
      'Content-Type': 'application/json',
      'Tokenparam': 'CosAppMakeBigMoney,' + ts,
      'userParams': '',
      'X-Device-Id': DEVICE,
      'User-Agent': 'cosav/3.0.45 (Android)',
    },
  });
  const text = await res.text();
  let j;
  try { j = JSON.parse(text); } catch { return { raw: text, status: res.status }; }
  if (j.data && typeof j.data === 'string') {
    try { j.decoded = JSON.parse(decrypt(j.data)); } catch (e) { j.decodeError = e.message; }
  }
  return j;
}

(async () => {
  const which = process.argv[2] || 'version';
  const out = await getJson(which === 'setting' ? '/site/setting' : '/ota/get_version');
  if (which === 'setting' && out.decoded) {
    const d = out.decoded;
    console.log(JSON.stringify({
      version: d.version, react_version: d.react_version,
      version_info: d.version_info, react_version_info: d.react_version_info,
      download_url: d.download_url, download_url2: d.download_url2,
    }, null, 2));
  } else {
    console.log(JSON.stringify(out, null, 2).slice(0, 3000));
  }
})();
