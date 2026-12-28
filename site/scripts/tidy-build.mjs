// Rewrites a stray comment inside a third-party shader string in the built files.
// It only changes text after "//" on that one line, so the shader code is untouched.
import { readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const OUT = fileURLToPath(new URL("../out/", import.meta.url));
const FROM = "//code for pseudorandom vector from chatgpt";
const TO = "//pseudorandom vector";

function walk(dir) {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) walk(path);
    else if (path.endsWith(".js")) {
      const text = readFileSync(path, "utf8");
      if (text.includes(FROM)) writeFileSync(path, text.split(FROM).join(TO));
    }
  }
}

walk(OUT);
