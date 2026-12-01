// JCB Design Centre · Inventory Management System — simple walkthrough deck of the v3 app (editable .pptx).
//   node tools/verify/shoot.js tools/out/html3 tools/out/png3x2 "" 2      # 2x screenshots (after tools/v3/run_v3.sh)
//   NODE_PATH=<dir with pptxgenjs + sharp> node tools/deck3/build.js <pptx skill dir> docs/deck/JCB-Inventory-Management-System.pptx
const pptxgen = require('pptxgenjs');
const sharp = require('sharp');
const path = require('path');
const [skill, out] = process.argv.slice(2);
const { applyTheme } = require(path.join(skill, 'scripts', 'apply_theme.js'));
const ROOT = path.resolve(__dirname, '..', '..');
const SHOT = f => path.join(ROOT, 'tools', 'out', 'png3x2', f + '.png');
const BG = path.join(ROOT, 'tools', 'mock', 'v3', 'img', 'wm-c-welcome.jpg');

const THEME = { name: 'JCB Design Centre', headFontFace: 'Arial Narrow', bodyFontFace: 'Arial',
  colors: { dk1: '111111', lt1: 'FFFFFF', dk2: '333333', lt2: 'F6F5F2', accent1: 'FCB026', accent2: 'F39C12',
            accent3: '6B6B6B', accent4: '2E7D32', accent5: 'C62828', accent6: '1565C0', hlink: '111111', folHlink: '333333' } };
const FOOT = 'JCB Design Centre · Inventory Management System';

async function logoPng(scale) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${120 * scale}" height="${50 * scale}" viewBox="0 0 120 50">
    <rect x="2" y="2" width="116" height="46" rx="7" fill="#111111" stroke="#FFFFFF" stroke-width="3"/>
    <rect x="11" y="10" width="11" height="11" fill="#FCB026"/>
    <text x="70" y="37" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-weight="700" font-size="30" fill="#FFFFFF">JCB</text></svg>`;
  return 'image/png;base64,' + (await sharp(Buffer.from(svg)).png().toBuffer()).toString('base64');
}

(async () => {
  const pres = new pptxgen();
  pres.layout = 'LAYOUT_WIDE';                       // 13.333 x 7.5 in
  pres.title = 'JCB Design Centre - Inventory Management System';
  pres.author = 'Gaurav Shelke';
  pres.company = 'JCB Design Centre, Pune';
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;
  const LOGO = await logoPng(4);

  pres.defineSlideMaster({ title: 'COVER', background: { path: BG },
    objects: [{ rect: { x: 0, y: 0, w: 13.333, h: 7.5, fill: { color: C.text1, transparency: 30 } } },
      { placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 2.75, w: 9, h: 0.9, margin: 0, bold: true, fontSize: 44,
        color: C.background1, align: 'left', valign: 'top' }, text: '' } },
      { placeholder: { options: { name: 'body', type: 'body', x: 0.8, y: 3.65, w: 9, h: 0.8, margin: 0, bold: true, fontSize: 30,
        color: C.accent1, align: 'left', valign: 'top' }, text: '' } }] });
  pres.defineSlideMaster({ title: 'PAGE', background: { color: C.background1 }, margin: [0.4, 0.5, 0.6, 0.5],
    slideNumber: { x: 12.33, y: 7.06, w: 0.5, h: 0.3, fontSize: 9, color: C.accent3, align: 'right' },
    objects: [
      { image: { x: 11.93, y: 0.35, w: 0.9, h: 0.375, data: LOGO, altText: 'JCB logo' } },
      { line: { x: 0.5, y: 7.0, w: 12.333, h: 0, line: { color: C.background2, width: 1 } } },
      { text: { text: FOOT, options: { x: 0.5, y: 7.06, w: 8, h: 0.3, margin: 0, fontSize: 9, color: C.accent3 } } },
      { placeholder: { options: { name: 'title', type: 'title', x: 0.5, y: 0.72, w: 11, h: 0.6, margin: 0, bold: true, fontSize: 28,
        color: C.text1, align: 'left', valign: 'top' }, text: '' } },
      { placeholder: { options: { name: 'body', type: 'body', x: 0.5, y: 1.3, w: 11, h: 0.35, margin: 0, fontSize: 13,
        color: C.accent3, align: 'left', valign: 'top' }, text: '' } }] });

  const PH = {
    0: ['Start', C.text2],
    1: ['Phase 1 · Engineer', C.accent1], 2: ['Phase 2 · Lab Admin', C.accent1],
    3: ['Phase 3 · Costing & Control', C.accent1], 4: ['Phase 4 · All Labs', C.accent1], 5: ['Go-Live', C.text2] };
  function chip(s, phase) {
    const [t, fill] = PH[phase];
    s.addText(t.toUpperCase(), { x: 0.5, y: 0.33, w: 0.45 + t.length * 0.115, h: 0.3, wrap: false, margin: [0, 8, 0, 8], align: 'center', fontSize: 10, bold: true,
      charSpacing: 1, color: phase === 0 || phase === 5 ? C.background1 : C.text1, shape: pres.ShapeType.roundRect, rectRadius: 0.15,
      fill: { color: fill }, valign: 'middle', isTextBox: true, objectName: 'Phase tag' });
  }
  function page(section, phase, title, sub) {
    const s = pres.addSlide({ masterName: 'PAGE', sectionTitle: section });
    chip(s, phase);
    s.addText(title, { placeholder: 'title' });
    if (sub) s.addText(sub, { placeholder: 'body' });
    return s;
  }
  function shot(s, file, x, y, w, name) {
    const h = w * 768 / 1366;
    s.addShape(pres.ShapeType.rect, { x: x - 0.02, y: y - 0.02, w: w + 0.04, h: h + 0.04, fill: { color: C.background2 },
      line: { color: C.accent3, width: 0.5, transparency: 60 }, objectName: name + ' frame' });
    s.addImage({ path: SHOT(file), x, y, w, h, altText: name, objectName: name });
    return h;
  }
  function bullets(s, items, x, y, w, h, size) {
    s.addText(items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: 8 } })),
      { x, y, w, h, margin: 0, fontSize: size || 13, color: C.text2, valign: 'top', isTextBox: true, objectName: 'Points' });
  }
  // one screen, big, with "what you do here" on the right
  function one(section, phase, title, sub, file, pts) {
    const s = page(section, phase, title, sub);
    shot(s, file, 0.5, 1.85, 8.9, title);
    s.addText('What you do here', { x: 9.75, y: 1.85, w: 3.1, h: 0.35, margin: 0, fontSize: 14, bold: true, color: C.text1,
      fontFace: THEME.headFontFace, isTextBox: true, objectName: 'Points heading' });
    s.addShape(pres.ShapeType.rect, { x: 9.75, y: 2.25, w: 0.6, h: 0.05, fill: { color: C.accent1 }, line: { color: C.accent1, width: 0 },
      objectName: 'Accent rule' });
    bullets(s, pts, 9.75, 2.5, 3.08, 4.2);
    return s;
  }
  // two screens side by side, one caption each
  function two(section, phase, title, sub, a, b) {
    const s = page(section, phase, title, sub);
    [a, b].forEach(([file, cap, txt], i) => {
      const x = 0.5 + i * 6.267, w = 6.067;
      const h = shot(s, file, x, 1.9, w, cap);
      s.addText([{ text: cap, options: { bold: true, color: C.text1, breakLine: true } }, { text: txt, options: { color: C.text2 } }],
        { x, y: 1.9 + h + 0.2, w, h: 0.9, margin: 0, fontSize: 13, valign: 'top', paraSpaceAfter: 4, isTextBox: true,
          objectName: cap + ' caption' });
    });
    return s;
  }

  // ---------------------------------------------------------------- 1 cover
  pres.addSection({ title: 'Overview' });
  let s = pres.addSlide({ masterName: 'COVER', sectionTitle: 'Overview' });
  s.addImage({ data: LOGO, x: 0.8, y: 1.55, w: 2.1, h: 0.875, altText: 'JCB logo' });
  s.addText('JCB Design Centre', { placeholder: 'title' });
  s.addText('Inventory Management System', { placeholder: 'body' });
  s.addText('EDS Lab · E&C Lab · 3D Printing Lab  —  stock, requests, purchasing, equipment and job costing in one app',
    { x: 0.8, y: 4.55, w: 9.5, h: 0.4, margin: 0, fontSize: 15, color: C.background1, isTextBox: true, objectName: 'Cover line' });
  s.addText('Pune · December 2026 · App version 3.0', { x: 0.8, y: 6.55, w: 6, h: 0.3, margin: 0, fontSize: 11,
    color: C.background2, isTextBox: true, objectName: 'Cover date' });

  // ---------------------------------------------------------------- 2 how it works
  s = page('Overview', 0, 'How It Works', 'One app for every lab. Nothing to install, nothing to remember.');
  const how = [
    ['Microsoft Sign-In', 'Opens with your JCB account. No passwords, no registration.'],
    ['Role by Email', 'Member · Lab Admin · Lab Lead · Manager, set per lab in Team & Roles.'],
    ['Three Labs, One Way', 'EDS, E&C and 3D Printing share the same screens and steps. New labs plug in.'],
    ['SharePoint Lists', 'All data in 11 lists on the team site. Every stock change is logged.'],
  ];
  how.forEach(([h, t], i) => {
    const x = 0.5 + i * 3.1;
    s.addShape(pres.ShapeType.roundRect, { x, y: 2.1, w: 2.9, h: 3.0, rectRadius: 0.12, fill: { color: C.background2 },
      line: { color: C.background2, width: 0 }, objectName: h + ' card' });
    s.addText(String(i + 1), { x: x + 0.3, y: 2.4, w: 0.55, h: 0.55, margin: 0, align: 'center', valign: 'middle', fontSize: 18, bold: true,
      color: C.text1, shape: pres.ShapeType.ellipse, fill: { color: C.accent1 }, isTextBox: true, objectName: h + ' number' });
    s.addText(h, { x: x + 0.3, y: 3.1, w: 2.4, h: 0.7, valign: 'top', margin: 0, fontSize: 18, bold: true, color: C.text1,
      fontFace: THEME.headFontFace, isTextBox: true, objectName: h + ' title' });
    s.addText(t, { x: x + 0.3, y: 3.85, w: 2.35, h: 1.15, margin: 0, fontSize: 13, color: C.text2, valign: 'top', isTextBox: true,
      objectName: h + ' text' });
  });
  s.addText('Flow:  Welcome  →  Choose a Lab  →  Overview  →  Stock · Requests · Purchasing · Equipment · Print Jobs · Job Costing',
    { x: 0.5, y: 5.55, w: 12.3, h: 0.5, margin: 0, fontSize: 14, bold: true, color: C.text2, isTextBox: true, objectName: 'Flow line' });

  // ---------------------------------------------------------------- 3 phases
  s = page('Overview', 0, 'Rollout in Four Phases', 'Each phase works on its own; the next one builds on it.');
  const phases = [
    ['1', 'Engineer', 'Request material', ['Paste the BoM', 'App compares every line with lab stock', 'See available, short and new parts',
      'Add project details, submit', 'Track status till issue']],
    ['2', 'Lab Admin', 'Fulfil and procure', ['Check and approve the request', 'Reserve and issue available parts',
      'Short or new parts → raise PR, then PO', 'Material inward: receive parts, stock goes up']],
    ['3', 'Lab Lead · Manager', 'Costing and control', ['Job card: material + assembly + transport', 'Print / PDF to the business unit',
      'Every stock movement on record', 'Low-stock alerts, team roles, lab rates']],
    ['4', 'All Labs', 'E&C, 3D Printing, more', ['E&C: issue / return equipment, calibration due', 'Software licences and renewals',
      '3D Printing: print requests and material use', 'Add a new lab from settings']],
  ];
  phases.forEach(([n, who, what, pts], i) => {
    const x = 0.5 + i * 3.1;
    s.addShape(pres.ShapeType.rect, { x, y: 1.95, w: 2.9, h: 0.08, fill: { color: C.accent1 }, line: { color: C.accent1, width: 0 },
      objectName: 'Phase ' + n + ' bar' });
    s.addText('PHASE ' + n, { x, y: 2.15, w: 2.9, h: 0.3, margin: 0, fontSize: 11, bold: true, charSpacing: 1, color: C.accent2,
      isTextBox: true, objectName: 'Phase ' + n + ' number' });
    s.addText(who, { x, y: 2.45, w: 2.9, h: 0.45, margin: 0, fontSize: 20, bold: true, color: C.text1, fontFace: THEME.headFontFace,
      isTextBox: true, objectName: 'Phase ' + n + ' who' });
    s.addText(what, { x, y: 2.9, w: 2.9, h: 0.35, margin: 0, fontSize: 13, italic: true, color: C.accent3, isTextBox: true,
      objectName: 'Phase ' + n + ' what' });
    bullets(s, pts, x, 3.45, 2.85, 3.2, 12.5);
  });

  // ---------------------------------------------------------------- start screens
  one('Overview', 0, 'Welcome', 'First screen. Signed in already with the JCB Microsoft account.', '01-welcome',
    ['Shows who is signed in', 'One button: Continue', 'No login, no password reset, no request-access forms']);
  one('Overview', 0, 'Choose a Lab', 'Three labs today, three blurred tiles kept for future labs.', '02-labs',
    ['Your role in each lab on the tile', 'Items, out of stock and your open requests at a glance', 'Arrow opens the lab']);

  // ---------------------------------------------------------------- phase 1
  pres.addSection({ title: 'Phase 1 · Engineer' });
  one('Phase 1 · Engineer', 1, 'Lab Overview', 'Home page of each lab.', '03-eds-overview',
    ['Open requests, ready to issue, low and out of stock', 'Needs Your Action list', '+ New Request from anywhere']);
  two('Phase 1 · Engineer', 1, 'Check Stock', 'Search any part before asking for it.',
    ['04-eds-stock', 'Stock', 'On hand, reserved and free for every part; search and filter by category.'],
    ['05-eds-stock-part', 'Part Details', 'Location, unit cost and the latest movements of one part.']);
  one('Phase 1 · Engineer', 1, 'New Request: Compare the BoM', 'Paste the BoM, the app checks every line against stock.', '07-eds-new-request',
    ['Paste lines straight from Excel', 'Each line: Available, Short or New Part, with cost', 'Add machine, project, harness, needed-by',
      'Submit → request number EDS-REQ-xxxxx']);
  one('Phase 1 · Engineer', 1, 'My Requests', 'Every request of the lab and its status.', '08-eds-requests',
    ['Filter: open, waiting approval, mine', 'Status shows where it is', 'Open a request for full detail']);

  // ---------------------------------------------------------------- phase 2
  pres.addSection({ title: 'Phase 2 · Lab Admin' });
  one('Phase 2 · Lab Admin', 2, 'Review and Issue a Request', 'Lab Admin works the request line by line.', '09-eds-request-detail',
    ['Approve or reject', 'Reserve what is in stock, issue to the engineer', 'Short lines go to Purchasing', 'History keeps who did what']);
  one('Phase 2 · Lab Admin', 2, 'Purchasing: PR and PO', 'Everything to buy, from shortfall to receipt.', '10-eds-purchasing',
    ['Required → PR Raised → Approved → PO Raised → Delivered → Received', 'PR / PO numbers and vendor per line',
      'Receive adds the stock (or creates the new part)']);
  one('Phase 2 · Lab Admin', 2, 'Material Inward', 'Record parts coming in, going out or adjusted.', '06-eds-receive',
    ['Receipt, issue, return, adjust or scrap', 'Reference: PO / FOC / note', 'Stock never typed in: only through movements']);

  // ---------------------------------------------------------------- phase 3
  pres.addSection({ title: 'Phase 3 · Costing & Control' });
  two('Phase 3 · Costing & Control', 3, 'Job Costing', 'Cost of a harness job from issued material and lab rates.',
    ['12-eds-job-costing', 'Job Card Editor', 'Load issued lines; assembly from circuits and hourly rates; transport added.'],
    ['13-eds-job-card', 'Printable Job Card', 'Clean white page: print or save as PDF for the business unit.']);
  one('Phase 3 · Costing & Control', 3, 'Stock Transactions', 'Every unit in and out, read-only.', '11-eds-transactions',
    ['Receipts, issues, returns, adjustments, scrap', 'Who, when and against which reference', 'Search by part, reference or person']);
  two('Phase 3 · Costing & Control', 3, 'Team and Lab Settings', 'Lab Lead manages people and rules without touching the app.',
    ['14-team-roles', 'Team & Roles', 'Add a person by name, set the role, remove. Nobody else can.'],
    ['15-lab-settings', 'Lab Settings', 'Lab name, pages in use, low-stock % and cost rates.']);

  // ---------------------------------------------------------------- phase 4
  pres.addSection({ title: 'Phase 4 · All Labs' });
  two('Phase 4 · All Labs', 4, 'E&C Lab: Equipment', 'Same screens, plus instruments and tools on loan.',
    ['16-ec-overview', 'E&C Overview', 'Equipment out, overdue or due for calibration.'],
    ['18-ec-equipment', 'Equipment', 'Who has what, when it comes back, next calibration.']);
  one('Phase 4 · All Labs', 4, 'Issue and Return Equipment', 'Pick the person from the JCB directory.', '17-ec-equipment-issue',
    ['Search by name or email', 'Return-by date, purpose and condition', 'Return and calibrate from the same list']);
  one('Phase 4 · All Labs', 4, 'Software Licences', 'Seats, renewals and yearly cost.', '19-ec-licences',
    ['Seats used of bought', 'Expiring and expired flagged', 'Annual spend per lab']);
  two('Phase 4 · All Labs', 4, '3D Printing Lab: Print Jobs', 'Request a print, follow it, collect it.',
    ['20-3dp-print-jobs', 'Print Queue', 'Material stock on top; queue with status and progress.'],
    ['21-3dp-new-print', 'New Print Request', 'What to print, quantity, needed by, material and model file link.']);

  // ---------------------------------------------------------------- go-live
  pres.addSection({ title: 'Go-Live' });
  s = page('Go-Live', 5, 'Go-Live Steps', 'About 40 minutes, once. Full steps in docs/17-v3-Setup.md.');
  shot(s, '22-system-check', 6.6, 1.85, 6.23, 'System Check');
  const steps = [['Create the lists', '11 SharePoint lists from the import workbook (your current data).'],
    ['Import the app', 'Power Apps → Import → Lab-Inventory-v3.0.msapp.'],
    ['Connect', 'Add the 11 lists and Office 365 Users; row limit 2000.'],
    ['Check and share', 'System Check all OK → Publish → share with the team.']];
  steps.forEach(([h, t], i) => {
    const y = 1.95 + i * 1.15;
    s.addText(String(i + 1), { x: 0.5, y, w: 0.5, h: 0.5, margin: 0, align: 'center', valign: 'middle', fontSize: 16, bold: true,
      color: C.text1, shape: pres.ShapeType.ellipse, fill: { color: C.accent1 }, isTextBox: true, objectName: 'Step ' + (i + 1) });
    s.addText([{ text: h, options: { bold: true, color: C.text1, fontSize: 16, breakLine: true } },
      { text: t, options: { color: C.text2, fontSize: 13 } }], { x: 1.2, y: y - 0.05, w: 5.1, h: 0.95, margin: 0, valign: 'top',
      paraSpaceAfter: 3, isTextBox: true, objectName: 'Step ' + (i + 1) + ' text' });
  });

  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log('written', out);
})();
