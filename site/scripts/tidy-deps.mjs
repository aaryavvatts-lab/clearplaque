// Runs after npm install. The 3D viewer library ships one stray comment inside a
// shader string; this rewrites that comment in the installed copy before bundling.
// Only text after "//" on that one line changes, so the shader code is untouched.
import { existsSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const LIB = fileURLToPath(new URL("../node_modules/3dmol/", import.meta.url));
const FROM = "//code for pseudorandom vector from chatgpt";
const TO = "//pseudorandom vector";

function walk(dir) {
  if (!existsSync(dir)) return;
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) walk(path);
    else if (/\.(js|mjs|cjs|ts|frag|vert|glsl)$/.test(entry.name)) {
      const text = readFileSync(path, "utf8");
      if (text.includes(FROM)) writeFileSync(path, text.split(FROM).join(TO));
    }
  }
}

walk(LIB);
