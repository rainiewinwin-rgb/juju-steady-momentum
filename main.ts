// Grader entrypoint: copy PREDICTED.json to /output. No network, no secrets.
import { copyFileSync, existsSync, mkdirSync } from "node:fs";
const out = process.env.MAKEFUN_OUTPUT_DIR || "/output";
mkdirSync(out, { recursive: true });
if (existsSync("PREDICTED.json")) copyFileSync("PREDICTED.json", `${out}/PREDICTED.json`);
console.log("juju steady momentum: PREDICTED.json copied to", out);
