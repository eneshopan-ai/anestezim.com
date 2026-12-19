import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { buildDb, type Db, type Meta } from '../src/lib/data';

export const meta = JSON.parse(readFileSync(new URL('../src/data/drugs.json', import.meta.url), 'utf8')) as Meta;
export const gz = readFileSync(new URL('../src/data/pairs.bin', import.meta.url));
const raw = gunzipSync(gz);
export const buf = raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer;
export const db: Db = buildDb(meta, buf);

import { buildBrandDb, type BrandMeta } from '../src/lib/brands';
export const brandMeta = JSON.parse(readFileSync(new URL('../src/data/brands.json', import.meta.url), 'utf8')) as BrandMeta;
export const brands = buildBrandDb(db, brandMeta);
