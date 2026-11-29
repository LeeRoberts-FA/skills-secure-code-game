// Welcome to Secure Code Game Season-2/Level-3!

// Follow the instructions below to get started:

// 1. test.js is passing but the code here is vulnerable
// 2. Review the code. Can you spot the bugs(s)?
// 3. Fix the code.js but ensure that test.js passes
// 4. Run hack.js and if passing then CONGRATS!
// 5. If stuck then read the hint
// 6. Compare your solution with solution.js

const express = require("express");
const { rateLimit } = require("express-rate-limit");
const bodyParser = require("body-parser");
const { SaxesParser } = require("saxes");
const multer = require("multer");
const path = require("path");
const fs = require("fs");
const os = require("node:os");
const { randomUUID } = require("node:crypto");
const app = express();

// Limit requests before parsing bodies. This in-memory store is suitable for the
// single-process training service only; production needs a shared bounded store.
const requestLimiter = rateLimit({ windowMs: 60_000, limit: 60, standardHeaders: "draft-8", legacyHeaders: false });
const uploadLimiter = rateLimit({ windowMs: 60_000, limit: 10, standardHeaders: "draft-8", legacyHeaders: false });
app.use(requestLimiter);

app.use(bodyParser.json());
app.use(bodyParser.text({ type: "application/xml" }));

const storage = multer.memoryStorage();
const upload = multer({ storage, limits: { fileSize: 1048576, files: 1 } });

app.post("/ufo/upload", uploadLimiter, upload.single("file"), (req, res) => {
  if (!req.file) {
    return res.status(400).send("No file uploaded.");
  }

  // Store outside the application directory under an unpredictable server name.
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), "scg-upload-"));
  fs.writeFileSync(path.join(directory, randomUUID()), req.file.buffer, { mode: 0o600, flag: "wx" });

  res.status(200).send("File uploaded successfully.");
});

app.post("/ufo", (req, res) => {
  const contentType = req.headers["content-type"];

  if (contentType === "application/json") {
    res.status(200).json({ ufo: "Received JSON data from an unknown planet." });
  } else if (contentType === "application/xml") {
    try {
      if (typeof req.body !== "string" || /<!\s*(?:DOCTYPE|ENTITY)\b/i.test(req.body)) {
        return res.status(400).send("Invalid XML: DTDs and entity declarations are prohibited");
      }
      const extractedContent = [];
      let depth = 0;
      let child = "";
      const parser = new SaxesParser({ xmlns: true });
      parser.on("doctype", () => { throw new Error("DTD prohibited"); });
      parser.on("error", error => { throw error; });
      parser.on("opentag", () => {
        depth += 1;
        if (depth > 64) throw new Error("XML depth limit exceeded");
        if (depth === 2) child = "";
      });
      const append = value => { if (depth >= 2) child += value; };
      parser.on("text", append);
      parser.on("cdata", append);
      parser.on("closetag", () => {
        if (depth === 2) extractedContent.push(child);
        depth -= 1;
      });
      parser.write(req.body).close();
      res.status(200).set("Content-Type", "text/plain").send(extractedContent.join(" "));
    } catch (error) {
      res.status(400).send("Invalid XML: malformed document");
    }
  } else {
    res.status(405).send("Unsupported content type");
  }
});

const PORT = process.env.PORT || 3000;
const server = app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});

module.exports = server;