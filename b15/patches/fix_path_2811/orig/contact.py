# -*- coding: utf-8 -*-
# b15 · контакт для ответа на заявку (t1503u): одно поле + согласие на обработку контактных данных. Уходит первой строкой поля message: «Контакт: …».
import html
e = lambda x: html.escape(str(x), quote=True)
CT = {
 'ru': dict(label='Как с вами связаться (почта или Telegram)', ph='name@example.com или @telegram',
            consent='Согласен(на) на обработку указанных контактных данных для ответа на заявку',
            need='Укажите почту или Telegram и отметьте согласие на обработку контактных данных.'),
 'en': dict(label='How to reach you (email or Telegram)', ph='name@example.com or @telegram',
            consent='I agree to the processing of the contact details provided in order to reply to my request',
            need='Enter an email or Telegram handle and tick the consent to process your contact details.'),
 'de': dict(label='Wie erreichen wir Sie (E-Mail oder Telegram)', ph='name@example.com oder @telegram',
            consent='Ich bin mit der Verarbeitung der angegebenen Kontaktdaten zur Beantwortung meiner Anfrage einverstanden',
            need='Geben Sie E-Mail oder Telegram an und bestätigen Sie die Einwilligung zur Verarbeitung der Kontaktdaten.'),
}
def field(lang):
    c = CT[lang]
    return (f'<fieldset class="contact"><label class="t" for="nv-contact">{e(c["label"])} <span aria-hidden="true">*</span></label>'
            f'<input id="nv-contact" name="contact" type="text" maxlength="120" autocomplete="email" inputmode="email" placeholder="{e(c["ph"])}" required aria-required="true">'
            f'<label class="consent"><input type="checkbox" id="nv-pdconsent" name="pdconsent" required> <span>{e(c["consent"])}</span></label>'
            f'<p class="warn" id="nv-cneed" role="alert" hidden>{e(c["need"])}</p></fieldset>')
JS = '<script src="/assets/contact.js" defer></script>'
