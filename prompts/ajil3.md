# Ажил 3 — Эвдэрсэн локаторыг солих санал

- **Туслах** локал Qwen2.5-Coder-3B-Instruct Q4_K_M, llama.cpp b13171
- **Огноо** 2026-12-16 (Улаанбаатар)

## Өгсөн хүсэлт

````text
A local Playwright test used #loginBtn and failed on version 2 with locator.click timeout waiting for that ID. Inspect the demo-v2.html DOM below. Propose one replacement CSS selector scoped to the login form (the semantic role/name locator will be evaluated separately). Explain in two short sentences why your selector identifies the intended button and what change would break it. Do not use tools or suggest changing HTML.

demo-v2.html
<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>
````

## Түүхий хариу

### Replacement CSS Selector

**Proposed Selector:** `form.auth-form button`

**Explanation:**

- **Identifies the Intended Button:** The selector `form.auth-form button` specifically targets the button within the form with the class `auth-form`. This ensures that the button is correctly identified, as it is the only button in the form with this class.
- **Change That Would Break It:** If the HTML structure were to change, such as the button being moved outside the form or having a different class, the selector would no longer correctly identify the intended button. This is because the selector is now scoped to the form with the class `auth-form`, which would no longer match if the button is no longer within that form or has a different class.

### Change That Would Break It

**Proposed Change:** Moving the button outside the form or changing its class.

**Explanation:**

- **Breaking the Selector:** If the button is moved outside the form, the selector `form.auth-form button` would no longer match, as it would no longer be within the form with the class `auth-form`.
- **Changing the Class:** If the button's class is changed, the selector `form.auth-form button` would no longer match, as it would no longer be within the form with the class `auth-form`. This is because the selector is now specifically scoped to the form with the class `auth-form`, which would no longer match if the button has a different class.

## Шалгалтын дараах тэмдэглэл

`form.auth-form button` v2 дээр нэг товч олсон. Хариулт “товчны class солигдоход эвдэрнэ” гэж андуурсан. Сонгогч зөвхөн формын class болон товчны тагийг зааж байгаа учраас товчны class солигдсон ч таарсан. Үүнийг healed тест дотор DOM-ийн class-ийг түр солиод дахин тоолж баталсан.
