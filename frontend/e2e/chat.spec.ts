import { cachedDetectionFixture, detailsFixture } from "./ai-fixture";
import { test, expect } from "@playwright/test";

test.beforeEach(async ({ page }, info) => {
  if (!info.title.includes("persisted real AI output"))
    await cachedDetectionFixture(page);
});

for (const width of [1440, 390]) {
  test(`chat keeps complete answers and readable sources at ${width}px`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 900 });
    const citations = [
      {
        id: "15741aab62a1-p2-c0",
        source_id: "15741aab62a1",
        title: "Gallup: Effective Team Conversations",
        page: 2,
      },
    ];
    const content =
      "Opening paragraph.\n\n" +
      Array.from(
        { length: 24 },
        (_, i) =>
          `${i + 1}. Explore the team's experience with an open-ended question, leaving room for different perspectives.\n`,
      ).join("\n") +
      "\nA long unbroken reference: " +
      "reference".repeat(65) +
      "\n\nFinal sentence is fully readable.";
    const history = [{ id: 1, role: "assistant", content, citations }];
    // Browser fixtures exercise presentation only; never generate real AI output.
    await page.route(/\/api\/ai\/history\?/, (route) =>
      route.fulfill({ json: history }),
    );
    await page.route(/\/api\/ai\/chat\?/, (route) => {
      history.push({
        id: 2,
        role: "assistant",
        content: "Follow-up answer.\n\n" + content,
        citations,
      });
      return route.fulfill({ json: { answer: history[1].content, citations } });
    });
    let generationRequests = 0;
    page.on("request", (request) => {
      if (
        request.method() === "POST" &&
        /\/api\/ai\/(details|score-notes)/.test(request.url())
      )
        generationRequests++;
    });
    await page.goto("/");
    const messages = page.locator(".chat-message.assistant");
    await expect(messages).toHaveCount(1);
    await expect(messages.first().locator("p")).toHaveText(content);
    const source = messages
      .first()
      .getByRole("link", {
        name: /Gallup: Effective Team Conversations · p\. 2/,
      });
    await expect(source).toHaveAttribute(
      "href",
      "/api/sources/15741aab62a1#page=2",
    );
    await expect(messages.first()).not.toContainText("15741aab62a1-p2-c0");
    await source.scrollIntoViewIfNeeded();
    await expect(source).toBeVisible();
    await page
      .getByRole("textbox", { name: "Message IQ12" })
      .fill("How should I follow up?");
    await page.getByRole("button", { name: "Send message" }).click();
    await expect(messages).toHaveCount(2);
    await expect(messages.last().locator("p")).toHaveText(
      "Follow-up answer.\n\n" + content,
    );
    await expect(messages.last().locator(".sources a")).toHaveCount(1);
    const answerStart = await page.locator(".chat-history").evaluate((history) => {
      const last = history.querySelector(".chat-message.assistant:last-child")!;
      return last.getBoundingClientRect().top - history.getBoundingClientRect().top;
    });
    expect(Math.abs(answerStart)).toBeLessThan(8);
    // Check the actual layout bounds, not just DOM text presence.
    const layout = await page.locator(".chat-history").evaluate((element) => {
      const paragraphs = Array.from(
        element.querySelectorAll(".chat-message p"),
      );
      const style = getComputedStyle(element);
      return {
        bounded:
          style.maxHeight !== "none" &&
          element.scrollHeight > element.clientHeight + 1,
        wrapped: paragraphs.every(
          (p) =>
            p.scrollWidth <= p.clientWidth + 1 &&
            p.scrollHeight <= p.clientHeight + 1,
        ),
        pageFits: document.documentElement.scrollWidth <= window.innerWidth + 1,
        preservesLines: paragraphs.every(
          (p) => getComputedStyle(p).whiteSpace === "pre-wrap",
        ),
      };
    });
    expect(layout).toEqual({
      bounded: true,
      wrapped: true,
      pageFits: true,
      preservesLines: true,
    });
    await page.reload();
    await expect(page.locator(".chat-message.assistant")).toHaveCount(2);
    await expect(
      page.locator(".chat-message.assistant").last().locator(".sources a"),
    ).toHaveCount(1);
    expect(generationRequests).toBe(0);
  });
}

test("Enter sends once, Shift+Enter inserts a newline, and composition does not send", async ({
  page,
}) => {
  const requests: { message: string; question: string }[] = [];
  let release!: () => void;
  const pending = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route(/\/api\/ai\/history\?/, (route) =>
    route.fulfill({ json: [] }),
  );
  await page.route(/\/api\/ai\/chat\?/, async (route) => {
    requests.push(route.request().postDataJSON());
    if (requests.length === 1) await pending;
    await route.fulfill({
      json: { answer: "Browser fixture reply", citations: [] },
    });
  });
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Exploring Q00" }),
  ).toBeVisible();
  const input = page.getByRole("textbox", { name: "Message IQ12" });
  await input.fill("hi");
  await input.press("Enter");
  await expect.poll(() => requests.length).toBe(1);
  await input.press("Enter");
  expect(requests).toEqual([{ message: "hi", question: "Q00" }]);
  await input.fill("Draft for my next question");
  release();
  await expect(page.locator(".chat-message.assistant")).toHaveCount(1);
  await expect(input).toHaveValue("Draft for my next question");
  await input.fill("First line");
  await input.press("Shift+Enter");
  await input.pressSequentially("Second line");
  await expect(input).toHaveValue("First line\nSecond line");
  expect(requests).toHaveLength(1);
  await input.dispatchEvent("keydown", {
    key: "Enter",
    code: "Enter",
    isComposing: true,
    keyCode: 229,
  });
  expect(requests).toHaveLength(1);
  await input.press("Enter");
  await expect(page.locator(".chat-message.assistant")).toHaveCount(2);
  expect(requests[1]).toEqual({
    message: "First line\nSecond line",
    question: "Q00",
  });
  await expect(input).toHaveValue("");
  await input.press("Enter");
  expect(requests).toHaveLength(2);
});

test("a pending chat reply cannot appear under a newly selected team", async ({
  page,
}) => {
  let release!: () => void;
  const pending = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route(/\/api\/ai\/history\?/, (route) =>
    route.fulfill({ json: [] }),
  );
  await page.route(/\/api\/ai\/chat\?/, async (route) => {
    await pending;
    await route.fulfill({
      json: { answer: "Reply for the previous team", citations: [] },
    });
  });
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Exploring Q00" }),
  ).toBeVisible();
  const sent = page.waitForRequest((request) =>
    /\/api\/ai\/chat\?/.test(request.url()),
  );
  await page
    .getByRole("textbox", { name: "Message IQ12" })
    .fill("What does this mean?");
  await page.getByRole("textbox", { name: "Message IQ12" }).press("Enter");
  await sent;
  await page.getByLabel("Team", { exact: true }).selectOption("WH-O01-T02");
  await expect(
    page.getByRole("heading", { name: "Exploring Q00" }),
  ).toBeVisible();
  const finished = page.waitForResponse((response) =>
    /\/api\/ai\/chat\?/.test(response.url()),
  );
  release();
  await finished;
  await expect(page.getByRole("textbox", { name: "Message IQ12" })).toHaveValue(
    "",
  );
  await expect(page.locator(".chat-message.assistant")).toHaveCount(0);
});

for (const scenario of [
  {name:"session",status:401,detail:"Select a manager profile",message:"Your session ended"},
  {name:"provider",status:503,detail:"The chat response failed validation",message:"couldn't produce a reliable answer"},
  {name:"finding",status:404,detail:"Finding not found for this team and year",message:"no longer shown"},
  {name:"gateway",status:502,detail:"",message:"couldn't reach the server",html:true},
] as const) {
  test(`chat ${scenario.name} failure stays beside the chat and preserves text`,async({page})=>{
    await page.route(/\/api\/ai\/history\?/,route=>route.fulfill({json:[]}));
    await page.route(/\/api\/ai\/chat\?/,route=>scenario.html
      ? route.fulfill({status:scenario.status,contentType:"text/html",body:"<h1>Gateway error</h1>"})
      : route.fulfill({status:scenario.status,json:{detail:scenario.detail}}));
    await page.goto('/');
    const input=page.getByRole('textbox',{name:'Message IQ12'});
    await input.fill('Please explain this finding');
    await input.press('Enter');
    const alert=page.locator('.chat-alert[role="alert"]');
    await expect(alert).toContainText(scenario.message);
    await expect(input).toHaveValue('Please explain this finding');
    await expect(page.locator('.error-banner')).toHaveCount(0);
    await expect(page.locator('.detection-chat .chat-alert')).toHaveCount(1);
    await expect(page.locator('.detection-chat .chat-input')).toBeVisible();
  });
}

test('busy chat retries once, then offers a local retry without losing text',async({page})=>{
  let attempts=0;
  await page.route(/\/api\/ai\/history\?/,route=>route.fulfill({json:[]}));
  await page.route(/\/api\/ai\/chat\?/,route=>{attempts++;return route.fulfill({status:409,headers:{'Retry-After':'2'},json:{detail:'Another AI request is in progress.',code:'ai_busy'}})});
  await page.goto('/');
  const input=page.getByRole('textbox',{name:'Message IQ12'});
  await input.fill('Keep this message');
  await input.press('Enter');
  await expect(page.locator('.chat-alert')).toContainText('busy finishing another request',{timeout:8000});
  expect(attempts).toBe(2);
  await expect(input).toHaveValue('Keep this message');
  await expect(page.locator('.chat-alert').getByRole('button',{name:'Retry'})).toBeVisible();
});

test('a greeting can be sent while detection details are still generating',async({page})=>{
  let finishDetails!:()=>void;
  const pendingDetails=new Promise<void>(resolve=>{finishDetails=resolve;});
  let chatMessage='';
  await page.route(/\/api\/ai\/history\?/,route=>route.fulfill({json:[]}));
  await page.route(/\/api\/ai\/details\/cached\?/,route=>route.fulfill({json:{available:false,details:null}}));
  await page.route(/\/api\/ai\/details\?/,async route=>{
    await pendingDetails;
    await route.fulfill({json:detailsFixture()});
  });
  await page.route(/\/api\/ai\/chat\?/,route=>{
    chatMessage=route.request().postDataJSON().message;
    return route.fulfill({json:{answer:'Hi! How can I help?',citations:[]}});
  });
  try{
    await page.goto('/');
    await expect(page.getByText('Generating detection details and three questions…')).toBeVisible();
    const input=page.getByRole('textbox',{name:'Message IQ12'});
    await input.fill('hi');
    await input.press('Enter');
    await expect(page.locator('.chat-message.assistant')).toContainText('Hi! How can I help?');
    expect(chatMessage).toBe('hi');
  }finally{finishDetails();}
});

test('stale details notice is local and chat still succeeds',async({page})=>{
  await page.route(/\/api\/ai\/history\?/,route=>route.fulfill({json:[]}));
  await page.route(/\/api\/ai\/chat\?/,route=>route.fulfill({json:{answer:'Current finding reply',citations:[],context_notice:'The detection details on screen were out of date, so IQ12 answered using the latest saved details for this finding.'}}));
  await page.goto('/');
  await page.getByRole('textbox',{name:'Message IQ12'}).fill('Explain this');
  await page.getByRole('textbox',{name:'Message IQ12'}).press('Enter');
  await expect(page.locator('.chat-alert[role="status"]')).toContainText('out of date');
  await expect(page.locator('.chat-message.assistant')).toContainText('Current finding reply');
  await expect(page.locator('.error-banner')).toHaveCount(0);
});
