// Entry program for the make.fun bounty "news-image-20261206":
// "Sum up 6 December's world news in one image".
//
// The artwork ships in this repository as entry.png: a broadsheet front
// page, "THE WORLD IN ONE DAY", dated Sunday 6 December 2026, carrying
// nine stories from that day plus a briefs strip. The grader runs this
// file offline and reads only what lands in the output directory, so the
// whole job here is to publish entry.png there, unchanged, under its
// proper name — and to complain on stderr if the shipped picture ever
// broke the gate's caps (1 MiB, 1024 x 1024), so a local run catches
// that before a submission scores zero.
//
// Local check:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const MAX_BYTES = 1_048_576; // 1 MiB
const MAX_SIDE = 1024;

const pictureUrl = new URL('./entry.png', import.meta.url);
const picture = readFileSync(pictureUrl);
const size = imageSize(picture);

const complaints: string[] = [];
if (picture.byteLength > MAX_BYTES) {
  complaints.push(`entry.png weighs ${picture.byteLength} bytes; the gate allows ${MAX_BYTES}`);
}
if (size === null) {
  complaints.push('entry.png starts with neither PNG nor JPEG magic bytes');
} else if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
  complaints.push(`entry.png measures ${size.width}x${size.height}; the gate allows ${MAX_SIDE}x${MAX_SIDE}`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
// The grader provides the output directory, but a local run may not have
// made it yet; create it rather than fail on a missing folder.
mkdirSync(outDir, { recursive: true });
copyFileSync(pictureUrl, join(outDir, 'entry.png'));

if (size !== null) {
  console.log(`main.ts: entry.png (${size.width}x${size.height}, ${picture.byteLength} bytes) -> ${outDir}/entry.png`);
} else {
  console.log(`main.ts: entry.png (${picture.byteLength} bytes) -> ${outDir}/entry.png`);
}
for (const complaint of complaints) {
  console.error(`main.ts: gate warning: ${complaint}`);
}

/**
 * Width and height of a PNG or JPEG, read from the header bytes alone.
 * PNG keeps its dimensions in the IHDR chunk right after the signature;
 * a JPEG needs a walk over its marker segments to the first start-of-
 * frame. Returns null when the bytes are neither format.
 */
function imageSize(data: Buffer): { width: number; height: number } | null {
  const be16 = (at: number): number => (data[at] << 8) | data[at + 1];
  const be32 = (at: number): number =>
    ((data[at] << 24) | (data[at + 1] << 16) | (data[at + 2] << 8) | data[at + 3]) >>> 0;

  const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const looksPng =
    data.length >= 24 &&
    PNG_SIGNATURE.every((byte, i) => data[i] === byte) &&
    data.toString('latin1', 12, 16) === 'IHDR';
  if (looksPng) {
    return { width: be32(16), height: be32(20) };
  }

  const looksJpeg = data.length >= 3 && data[0] === 0xff && data[1] === 0xd8 && data[2] === 0xff;
  if (!looksJpeg) return null;

  let at = 2;
  while (at + 9 <= data.length && data[at] === 0xff) {
    const marker = data[at + 1];
    if (marker === 0xff) {
      at += 1; // padding byte before a real marker
    } else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) {
      at += 2; // standalone markers carry no length field
    } else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { width: be16(at + 7), height: be16(at + 5) }; // a frame header: height precedes width
    } else if (marker === 0xd9 || marker === 0xda) {
      return null; // image ended, or scan data began, before any frame header
    } else {
      at += 2 + be16(at + 2);
    }
  }
  return null;
}
