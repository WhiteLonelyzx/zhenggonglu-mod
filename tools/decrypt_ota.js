const fs = require('fs');
const crypto = require('crypto');
const KEY = Buffer.from('7fb64a1c0e355b8b0c7c48744e2a90eb4734a329980dfc1f1524375b7d804c47', 'hex');
const IV = Buffer.from('e743aa9b9fad9ae4e7a6e0ffa254fbf2', 'hex');
const src = process.argv[2];
const dst = process.argv[3];
const raw = fs.readFileSync(src);
const d = crypto.createDecipheriv('aes-256-cbc', KEY, IV);
d.setAutoPadding(true);
const out = Buffer.concat([d.update(raw), d.final()]);
fs.writeFileSync(dst, out);
console.log('decrypted bytes:', out.length, 'magic:', out.slice(0, 4).toString('hex'),
  'isZip:', out[0] === 0x50 && out[1] === 0x4b);
