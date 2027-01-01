/**
 * One-click setup of the Splitwise 2-minute survey and a separate sign-up form.
 * 1. Go to script.google.com, click New project.
 * 2. Delete the sample code, paste ALL of this file, click Save.
 * 3. Choose the function createForms in the toolbar and click Run. Approve the permissions (Forms, Drive, Sheets).
 * 4. Open View > Logs (or Execution log). It prints 4 links: the survey (share this), the survey edit link, the sign-up form (share this) and the sign-up edit link.
 * Responses go into a Google Sheet created for each form. The survey asks for no names, emails, phones, UPI IDs or screenshots.
 */
function createForms() {
  var s = FormApp.create('How groups settle shared expenses on Splitwise (2 minutes)');
  s.setDescription('This is a student project about Splitwise and other ways groups settle shared expenses. We do not ask for names, UPI IDs, phone numbers or screenshots. Please do not mention names of people in your group. Think of one recent shared expense.');
  s.setCollectEmail(false);
  s.setLimitOneResponsePerUser(false);
  s.setShowLinkToRespondAgain(false);

  var q1 = s.addMultipleChoiceItem().setTitle('Q1. In the last 3 months, did you share an expense with a group?').setRequired(true);
  q1.setChoices([q1.createChoice('Yes', FormApp.PageNavigationType.CONTINUE), q1.createChoice('No', FormApp.PageNavigationType.SUBMIT)]);

  mc(s, 'Q2. Think of the most recent one. What kind of group was it?', ['Trip', 'Flatmates', 'Couple', 'Colleagues', 'Family', 'Friends']);
  mc(s, 'Q3. Who paid?', ['I paid all', 'I paid part', 'Someone else paid']);
  mc(s, 'Q4. Where does it stand, and if settled how long did it take?', ['Fully settled the same day', 'Fully settled within 7 days', 'Fully settled after more than 7 days', 'Partly settled', 'Not settled']);
  cb(s, 'Q5. How did the money move? (tick all that apply)', ['In Splitwise', 'Direct UPI, then recorded in Splitwise', 'Direct UPI, not recorded', 'Cash', 'Waived', 'Not paid yet']);
  mc(s, 'Q6. If it is not fully settled, what is the main reason? (skip if fully settled)', ['Awkward to ask', 'Unsure the balance is right', 'Waiting for trip or month end', 'Small amount', 'Forgot', 'Disagreement', 'Waiting for someone else to go first', 'Other'], false);
  mc(s, 'Q7. Do you trust the Splitwise balance you see?', ['Yes', 'I check the amounts, who took part, or the split', 'I doubt it']);
  cb(s, 'Q8. What did you say to the group about it? (tick all that apply)', ['Messaged', 'Said in person', 'Joked', 'Said nothing']);
  s.addParagraphTextItem().setTitle('Q9. What would make settling happen sooner for you? (optional, no names please)').setRequired(false);
  s.setConfirmationMessage('Thank you. If you would like to try a small Splitwise settle-up tool for 20 minutes, use the sign-up link you were sent.');

  var ssS = SpreadsheetApp.create('Survey responses (Splitwise project)');
  s.setDestination(FormApp.DestinationType.SPREADSHEET, ssS.getId());

  var f = FormApp.create('Try a small Splitwise tool for 20 minutes (separate from the survey)');
  f.setDescription('A student project on how groups settle shared expenses. You would try a small Splitwise settle-up tool on a real recent shared expense, for 20 minutes. Please give a first name or a WhatsApp number, and when you are free. Do not share anyone else\'s name or any UPI details.');
  f.setCollectEmail(false);
  f.setLimitOneResponsePerUser(false);
  f.addTextItem().setTitle('Your first name').setRequired(true);
  f.addTextItem().setTitle('WhatsApp number or Instagram handle to reach you').setRequired(true);
  f.addParagraphTextItem().setTitle('Evenings you are free between Jan 5 and Jan 7 (around 7 PM)').setRequired(true);
  var ssF = SpreadsheetApp.create('Chat sign-ups (private, Splitwise project)');
  f.setDestination(FormApp.DestinationType.SPREADSHEET, ssF.getId());

  Logger.log('SURVEY (share this): ' + s.getPublishedUrl());
  Logger.log('SURVEY edit link: ' + s.getEditUrl());
  Logger.log('SIGN-UP (share this): ' + f.getPublishedUrl());
  Logger.log('SIGN-UP edit link: ' + f.getEditUrl());
}

function mc(form, title, choices, required) {
  form.addMultipleChoiceItem().setTitle(title).setChoiceValues(choices).setRequired(required !== false);
}
function cb(form, title, choices) {
  form.addCheckboxItem().setTitle(title).setChoiceValues(choices).setRequired(false);
}
