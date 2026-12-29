const assert = require("node:assert/strict");
const fs = require("node:fs");
const { randomBytes } = require("node:crypto");
const { chromium } = require("playwright");
const base = "http://localhost:8090";
const account = "pilot-admin";
const postName = "quickstart-smoke";
const marker = "QuickStart Halo content verified";
const api = "/apis/api.console.halo.run/v1alpha1/posts";

async function publish(permalinkFile) {
  const password = randomBytes(24).toString("hex") + "aA1!";
  const browser = await chromium.launch({
    executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE,
    headless: true,
  });
  try {
    const ctx = await browser.newContext();
    await ctx.route("**/*", r => new URL(r.request().url()).origin === base ? r.continue() : r.abort());
    const page = await ctx.newPage();
    const setup = await page.request.post(base + "/system/setup", {
      headers: {Accept: "application/json"},
      form: {username: account, password, siteTitle: "QuickStart Halo Pilot", language: "en", externalUrl: base, email: "pilot@example.invalid"},
      maxRedirects: 0, timeout: 20000,
    });
    assert.equal(setup.status(), 204, "Halo site setup");
    console.log("Halo site initialized.");

    await page.goto(base + "/console/", {waitUntil: "domcontentloaded", timeout: 20000});
    await page.locator("form#login-form input[name=username]").fill(account);
    await page.locator("form#login-form input[type=password]").fill(password);
    await Promise.all([
      page.waitForURL(url => url.origin === base && url.pathname.startsWith("/console"), {timeout: 20000}),
      page.locator("form#login-form button[type=submit]").click(),
    ]);
    const headers = {Accept: "application/json"};
    const list = await page.request.get(base + api, {headers, maxRedirects: 0});
    assert.equal(list.status(), 200, "Authenticated admin can list posts.");
    assert.match(list.headers()["content-type"], /application\/json/);
    console.log("Halo admin authenticated through the browser.");

    const html = "<p>" + marker + "</p>";
    const draft = await page.request.post(base + api, {
      headers, maxRedirects: 0,
      data: {
        post: {
          apiVersion: "content.halo.run/v1alpha1", kind: "Post", metadata: {name: postName},
          spec: {title: "QuickStart Smoke", slug: postName, visible: "PUBLIC", deleted: false,
                 publish: false, allowComment: false, pinned: false, excerpt: {autoGenerate: true}},
        },
        content: {raw: html, rawType: "HTML", content: html},
      },
    });
    assert.equal(draft.status(), 200, "Draft created.");
    assert.equal((await draft.json()).metadata.name, postName);
    const publish = await page.request.put(base + api + "/" + postName + "/publish", {headers, maxRedirects: 0});
    assert.equal(publish.status(), 200, "Draft published.");
    const permalink = new URL((await publish.json()).status.permalink, base);
    assert.equal(permalink.origin, base, "Published link is local.");
    fs.writeFileSync(permalinkFile, permalink.pathname + permalink.search, {mode: 0o600});
    console.log("Halo article published.");
  } finally {
    await browser.close();
  }
}
async function verify(permalinkFile) {
  const permalink = new URL(fs.readFileSync(permalinkFile, "utf8"), base);
  assert.equal(permalink.origin, base, "Read only from the local test site.");
  const resp = await fetch(permalink, {redirect: "error", signal: AbortSignal.timeout(15000)});
  assert.equal(resp.status, 200, "Public article is readable.");
  assert.ok((await resp.text()).includes(marker), "Public article contains the test content.");
  console.log("Anonymous reader can see the article.");
}

async function run() {
  const [command, permalinkFile] = process.argv.slice(2);
  if (command === "publish" && permalinkFile) {
    await publish(permalinkFile);
    await verify(permalinkFile);
  } else if (command === "verify" && permalinkFile) {
    await verify(permalinkFile);
  } else {
    throw new Error("Usage: node smoke-post.cjs (publish|verify) PERMALINK_FILE");
  }
}

run().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
