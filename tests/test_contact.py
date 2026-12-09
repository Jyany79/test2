"""keep.md 6절 문의 (59~61줄) — 문의를 보내면 감사 화면이 뜬다."""
import importlib
import json

from django.apps import apps
from django.core import mail

from tests import support

URL = "/contact-us/"
FIELDS = ["subject", "your_name", "your_email", "purpose", "body"]
VALID = {
    "subject": "Rye on Sunday?",
    "your_name": "Test Visitor",
    "your_email": "visitor@example.com",
    "purpose": "Question",
    "body": "Do you bake rye bread on Sundays?",
}


def form_controls(screen):
    """문의 화면의 입력 칸: 이름표, 필수 표시, 칸의 종류, 선택지, 미리 든 값."""
    form = screen.main.find(lambda n: n.tag == "form")
    labels = {n.attrs.get("for"): support.text_of(n) for n in form.find_all(lambda n: n.tag == "label")}
    lines = support.text_lines(form)
    out = []
    for node in form.find_all(lambda n: n.tag in ("input", "select", "textarea")):
        name = node.attrs.get("name")
        if not name or name == "csrfmiddlewaretoken":
            continue
        label = labels.get(node.attrs.get("id"))
        kind = node.attrs.get("type", "text") if node.tag == "input" else node.tag
        entry = {
            "name": name,
            "이름표": label,
            "필수 표시": bool(label) and label in lines and lines.index(label) + 1 < len(lines)
            and lines[lines.index(label) + 1] == "*",
            "종류": kind,
            "필수": "required" in node.attrs,
            "미리 든 값": node.attrs.get("value") if node.tag == "input" else None,
        }
        if node.tag == "select":
            entry["선택지"] = [support.text_of(o) for o in node.find_all(lambda n: n.tag == "option")]
        out.append(entry)
    return out


def submissions():
    FormSubmission = apps.get_model("wagtailforms", "FormSubmission")
    out = []
    for sub in FormSubmission.objects.order_by("pk"):
        data = sub.form_data
        if isinstance(data, str):
            data = json.loads(data)
        out.append(data)
    return out


class ContactTests(support.BakeryTestCase):
    def test_L59_form_fields(self):
        """59: `/contact-us/` 입력 칸: `subject`, `your_name`, `your_email`(이메일 형식), `purpose`(선택형), `body`. 필수 칸에 표시가 있다."""
        data = {"fields": FIELDS, "email": "your_email", "choice": "purpose"}
        screen = self.screen(URL)
        controls = form_controls(screen)
        by_name = {c["name"]: c for c in controls}
        self.assertEqual([c["name"] for c in controls], data["fields"])
        self.assertEqual(by_name[data["email"]]["종류"], "email")
        self.assertEqual(by_name[data["choice"]]["종류"], "select")
        observed = {"응답": screen.status, "입력 칸": controls, "글": screen.main_lines()}
        self.expect(observed)

    def test_L60_validation_errors__legacy_bug(self):
        """[원본 버그] 60: 필수 칸이 비었거나 형식이 틀리면 오류를 보여 준다.

        원본 버그: 오류 문구가 화면에 나오는 칸은 subject뿐이다(templates/base/form_page.html:29-35).
        다른 칸이 틀려도 보내지지 않을 뿐, 무엇이 틀렸는지는 보이지 않는다.
        """
        cases = {
            "모두 비움": {},
            "subject만 비움": dict(VALID, subject=""),
            "이메일 형식이 틀림": dict(VALID, your_email="not-an-email"),
            "선택지에 없는 값": dict(VALID, purpose="Complaint"),
        }
        before = len(submissions())
        observed = {}
        for label, post in cases.items():
            screen = support.Screen(self.client.post(URL, post))
            observed[label] = {"응답": screen.status, "오류": screen.alerts(),
                               "입력 칸에 남은 값": {c["name"]: c["미리 든 값"] for c in form_controls(screen)}}
        observed["저장된 제출 수 변화"] = len(submissions()) - before
        self.assertEqual(observed["저장된 제출 수 변화"], 0)
        self.expect(observed)

    def test_L61_submit_thank_you_saved_and_mailed(self):
        """61: 보내면 감사 화면(thank_you_text)이 뜨고, 보낸 내용이 저장되며 메일이 발송된다 (개발 환경에서는 콘솔 출력).

        테스트에서는 Django가 메일을 메모리에 모은다(mail.outbox). 개발 설정의 메일 방식이 콘솔인지도 본다.
        """
        dev = importlib.import_module("bakerydemo.settings.dev")
        data = {"post": VALID, "dev_email_backend": "django.core.mail.backends.console.EmailBackend"}
        self.assertEqual(dev.EMAIL_BACKEND, data["dev_email_backend"])
        before = submissions()
        response = self.client.post(URL, data["post"])
        screen = support.Screen(response)
        after = submissions()
        observed = {
            "응답": screen.status,
            "탭 제목": screen.title,
            "감사 화면 글": screen.main_lines(),
            "새로 저장된 제출": after[len(before):],
            "메일": [{"제목": m.subject, "보낸 이": m.from_email, "받는 이": m.to, "본문": m.body.splitlines()}
                   for m in mail.outbox],
        }
        self.assertEqual(len(after) - len(before), 1)
        self.expect(observed)
