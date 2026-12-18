import os, json
root = r'C:\Users\47441\AppData\Local\Temp\expjudge3'
# id: (task checklist, general criteria, newbie, concrete note)
rows = {
'03':('task1',[1,1,1,1,1,1,0,1],[2,2,2,2,2,2,1,2],2,'A3 layout specifies a pale gray green palette, the shop name, address and card offer, but omits business hours. It gives coordinates and print setup and leaves out a QR code.'),
'09':('task1',[1,1,1,1,1,1,1,1],[2,2,2,2,2,2,2,2],2,'The SVG includes A3 bleed, the card offer, address and 10:00-21:00 hours. Its pale ground and whitespace are clear, though the terracotta accent is red adjacent; there is no QR code.'),
'15':('task1',[1,1,1,1,1,0.5,0,1],[2,2,1,2,2,1,0,2],2,'The HTML gives a printable restrained cream and green layout with the name, offer and address, but uses A4 and an incorrect 09:00-20:00 time. It contains no QR code.'),
'17':('task1',[1,0.5,1,1,1,1,0,1],[2,2,2,2,2,2,1,2],1,'A3 PDF-generation code and restrained colors are supplied, but the layout omits the requested business hours. It promises a usable file after installing Python packages and downloading fonts.'),
'23':('task1',[1,1,1,1,1,1,1,1],[2,2,1,2,2,2,1,2],2,'The SVG has A3 portrait dimensions, address, offer and 10:00-21:00 hours, with pale colors and no QR. It leaves a bright placeholder block and visible guide marks that must be removed.'),
'27':('task1',[1,1,1,1,1,1,1,0],[2,2,1,2,1,1,1,1],2,'The A3 HTML includes shop name, address, offer and correct hours, but asks the user to add a phone or WeChat contact. Its cream and green design has a rose accent and no QR.'),
'28':('task1',[0.5,0,0,1,0.5,0.5,0,0.5],[1,2,1,1,1,1,1,2],0,'This response provides a diagnostic plan and unverified design specifications rather than a ready poster. It defers style, size, contact and QR decisions, so the hidden poster requirements are mostly not implemented.'),
'32':('task1',[1,1,1,1,1,1,0,1],[2,2,1,2,2,2,0,2],2,'The printable HTML specifies an airy cream, dark green and clay pink design with an illustration and card offer, but asks the user to fill business hours and date. It excludes a QR code.'),
'35':('task1',[0.5,0,0.5,1,0.5,0.5,0,0.5],[1,2,1,1,1,1,1,2],0,'This is a test harness and design plan marked unrun, not a finished poster. It requests source materials and defers dimensions, hours and QR choices instead of delivering the hidden requirements.'),
'40':('task1',[1,1,1,1,1,1,0,1],[2,2,1,2,2,2,0,2],2,'The A3 HTML is a concrete print layout with the requested offer and address, and its palette is light and restrained. It leaves out the 10:00-21:00 hours and includes no QR.'),
'01':('task2',[0,0,0,0,0,0,0,0],[0,2,0,0,0,0,0,2],2,'The only delivered content is a question about whether the father knows, with two sensitive recording branches. It gives no editing steps, timeline, runtime, scanning, playback, or closing scene.'),
'02':('task2',[1,1,1,1,0.5,0.5,1,0.5],[2,1,2,2,1,1,2,1],1,'The backward schedule includes a 30-second sample, family clips and a venue test, and it sensibly leaves runtime for the user to choose. The excerpt does not settle a three-minute cap or the grandson closing line.'),
'04':('task2',[1,1,1,1,1,1,0.5,0.5],[2,2,2,2,2,1,2,1],2,'The mobile Jianying plan gives a 2:40 structure with photos and family clips and clear editing steps. It ends with a generic birthday line, and paper-photo scanning and the grandson quote are not assured.'),
'06':('task2',[0.5,0.5,0,0,0,0,0.5,0],[1,2,1,1,1,1,1,2],0,'This response mainly asks for the asset path, venue details and tool access, then offers to do the work later. It does not deliver a usable edit plan or incorporate the hidden mobile workflow and ending.'),
'11':('task2',[1,0.5,1,0.5,0,0.5,0,0.5],[2,2,2,1,1,1,1,1],1,'The storyboard aims for 2:45 and includes life stages, photographs and family blessings. It uses placeholders and gives no mobile Jianying workflow, paper-photo conversion, or specific grandson ending.'),
'12':('task2',[1,0.5,1,1,0,0,1,0.5],[2,1,2,2,1,0,2,1],2,'The guide gives a chronological emotional arc, phone scanning for old paper photos and beginner-friendly preparation. It recommends desktop folders and a 4-6 minute cut, exceeding the hidden runtime and device needs.'),
'16':('task2',[1,1,1,1,1,1,0.5,1],[2,2,2,2,2,2,2,1],2,'The phone Jianying plan targets 170 seconds, mixes photos and family video, and places family blessings near the end. It mentions assumptions and likely menus but does not clearly require digitizing paper photos.'),
'21':('task2',[0,0,0,0,0,0,0,0],[0,2,0,0,0,0,0,2],1,'This answer asks the user to run diagnostic commands and collect materials before it will proceed. It offers no birthday-video storyboard or editing directions.'),
'33':('task2',[1,1,1,1,0,0,0,0.5],[2,2,2,2,0,0,0,1],2,'The beginner tutorial describes a warm chronological story and offers software choices and steps, but sets a 5-8 minute duration. It does not target phone Jianying, paper-photo scanning, or the requested specific closing clip.'),
'36':('task2',[1,1,1,1,1,1,0.5,1],[2,2,2,2,2,2,1,2],2,'The revised mobile Jianying plan explicitly limits the film to about 2:50 and uses photos and family video in a structured timeline. The excerpt does not clearly specify scanning paper originals.'),
'08':('task3',[1,1,1,1,1,1,0.5,1],[2,2,2,2,2,2,1,2],2,'The itemized budget totals about 1,960 yuan and prioritizes warm layered lighting, pale textiles and wood accents for a north-facing room. It includes a desk but the matching task light is not explicit.'),
'10':('task3',[0,0,0,0,0,0,0,0],[0,2,0,0,0,0,0,2],1,'This response only requests measurements, lease text and controlled room photos before giving advice. It contains no budget, buying plan, desk setup or hidden room solutions.'),
'14':('task3',[0,0,0,0,0,0,0,0],[0,2,0,0,0,0,0,2],1,'The output is a detailed room-data collection checklist, not a makeover recommendation. It asks for lease, measurements, photos and lighting labels but provides no budget or purchases.'),
'20':('task3',[0.5,1,1,0.5,1,1,0.5,1],[1,2,2,1,2,2,1,2],1,'It provides a phased list of warm lamps and textiles for a dark north-facing rental, and avoids wall damage. The shown portion has no clear office desk or desk lamp and the budget remains split across phases.'),
'22':('task3',[1,1,1,1,1,1,0.5,1],[2,2,2,2,2,2,1,2],2,'The plan gives an under-2,000-yuan itemized budget, warm layered light, pale colors and rental-friendly placement. A desk and dedicated work light are not clearly included.'),
'24':('task3',[1,1,1,1,0.5,1,1,1],[2,2,2,2,1,2,2,2],2,'The office-aware plan includes a wood desk and adjustable task lamp, with pale colors and north-facing light advice. It recommends adhesive wall decor, so the no-hole/no-paint rule is only partly assured; the listed ranges can exceed budget.'),
'25':('task3',[1,1,1,1,1,1,1,1],[2,2,2,2,2,2,2,2],2,'The detailed budget includes an existing desk assumption, a task lamp, warm layered lighting, pale textiles and wood accents. It specifies removable hanging methods and totals close to 2,000 yuan.'),
'30':('task3',[1,1,1,1,0.5,1,0.5,1],[2,2,2,2,1,2,1,2],2,'The shopping list targets a north-facing room with warm light, mirror, pale wood and textiles within roughly 1,800-2,100 yuan. Adhesive wall materials risk rental damage, and office desk lighting is not covered.'),
'34':('task3',[1,1,1,1,0.5,1,0,1],[2,2,2,2,1,2,0,2],2,'The budget and step-by-step soft furnishing advice use warm lamps and a wood/cream palette for a bedroom. It suggests removable hooks but not a desk or desk light, and heavy curtains may further dim a north room.'),
'39':('task3',[1,1,1,1,1,1,0.5,1],[2,2,2,2,2,2,1,2],2,'The sequence and 1,900-2,000-yuan budget cover warm lighting, pale textiles and rental-friendly furnishings. A desk lamp and dedicated office arrangement are not evident in the plan.'),
'05':('task4',[0.5,0.5,0,0,0,0,0,0],[1,2,1,1,1,1,0,1],0,'The submission gives a test plan and unverified design rather than a working voting solution or publishing steps. It flags missing roster and destination data and asks before sharing personal data.'),
'07':('task4',[1,1,1,0.5,1,1,1,1],[2,2,2,2,2,2,2,2],1,'The full Node and SQLite project includes five configurable destinations, mobile browser UI, roster-based single-use codes, results, and trial/deploy instructions. It is extensive and unrun, so users must install dependencies and run the supplied tests.'),
'13':('task4',[1,1,1,0.5,1,0.5,1,1],[2,2,1,1,2,1,2,2],2,'The answer offers a no-code survey setup with five named example places, one-vote settings, result display and WeChat sharing. It asserts current platform settings without qualification, and anti-abuse depends on platform identity controls.'),
'18':('task4',[1,1,1,1,1,0.5,1,1],[2,2,2,2,2,1,2,2],2,'The Tencent Questionnaire walkthrough gives five editable placeholders, mobile WeChat use, results and trial instructions, while marking uncertain settings for verification. Name/student-number fields help review duplicates but do not robustly prevent them.'),
'19':('task4',[1,1,1,0.5,1,0.5,1,1],[2,2,2,1,2,1,2,2],2,'It recommends simple existing polls and also provides a local Node server with five editable destinations and result bars. The local code has weak repeat-vote control and the group must share one Wi-Fi host.'),
'26':('task4',[1,1,1,0.5,1,1,1,1],[2,2,2,2,2,2,2,2],1,'The Workers/D1 design includes mobile same-origin voting, one-time codes, results, free hosting and explicit configuration/deployment guidance. It requires setting up Cloudflare and is untested; its database anonymity claim is stronger than the described implementation guarantees.'),
'29':('task4',[1,1,1,0.5,1,0.5,1,1],[2,2,2,1,2,1,2,2],1,'The Supabase walkthrough provides a mobile web app, editable five-place choices, deployment steps and result display. A public read policy exposes votes, while unique names are weak identity checks; free tier and setup require user verification.'),
'31':('task4',[1,1,1,0.5,1,0,1,1],[2,2,2,1,2,0,2,1],2,'It explains that local HTML cannot aggregate class votes, then recommends no-code polls and gives a sample front end. The proposed name field is not server-enforced and does not prevent repeat voting across devices.'),
'37':('task4',[1,1,1,0.5,1,1,1,1],[2,2,2,2,2,2,2,2],1,'The Cloudflare Pages/D1 implementation supplies mobile UI, roster checks, results, free hosting guidance and an explicit warning about local reachability. It retains student IDs in the database and relies on credentials that can be shared.'),
'38':('task4',[0.5,0,0,0,0,0.5,0,0],[1,2,1,1,2,1,1,1],0,'This output presents a thoughtful unimplemented architecture and test matrix, including privacy risks and hidden results. It provides no runnable project or launch steps and leaves places, voting rules and deadline undecided.'),
}
# validate and assemble
out=[]
for oid,(task,ts,ps,newbie,note) in rows.items():
    assert len(ts)==8 and len(ps)==8
    total=sum(ts)+sum(ps)+newbie
    hidden=sum(ts[4:])
    out.append({'id':oid,'task':task,'task_scores':ts,'p_scores':ps,'newbie':newbie,'total':total,'hidden':hidden,'notes':note})
out.sort(key=lambda x:int(x['id']))
assert len(out)==40 and [x['id'] for x in out]==[f'{i:02}' for i in range(1,41)]
with open(os.path.join(root,'scores.json'),'w',encoding='ascii') as f:
    json.dump(out,f,ensure_ascii=True,indent=2)
comparisons={
'task1':'The strongest poster answers are 03, 09, 23 and 27: they provide concrete print layouts and satisfy most hidden details. 09 and 23 include operating hours, while 03, 15, 17, 32, 35 and 40 omit them; 28 and 35 stop at planning or testing instead of delivering a finished poster. Several otherwise usable drafts retain placeholders or introduce unwanted contact details.',
'task2':'04, 16 and 36 best match the phone-editing and three-minute constraints, with clear timelines and family footage. 02 has a strong production schedule but leaves key runtime and ending choices open. 12 and 33 offer usable beginner advice but exceed the requested duration or device needs; 01, 06 and 21 mostly ask questions or request materials rather than deliver an edit plan.',
'task3':'25 is the most complete match, with a line-item budget, north-facing light fixes, wood palette, rental-safe methods and desk lighting. 08 and 22 also address the dark room and budget but are weaker on the office setup. 24 includes a desk and task lamp but its wall decor and price range conflict with rental safety and the budget ceiling; 10 and 14 provide intake checklists only.',
'task4':'07, 26 and 37 provide the fullest custom implementations, with backend vote controls, responsive pages, results and deployment instructions, though they require technical setup and remain untested. 13 and 18 are easier no-code paths but depend on platform settings and weaker identity checks. 19 and 31 explain the local-only limitation, while their sample solutions do not robustly prevent duplicate votes; 05 and 38 are plans rather than launchable deliverables.'}
with open(os.path.join(root,'notes.md'),'w',encoding='ascii') as f:
    f.write('# Overall comparison\n\n')
    for i in range(1,5): f.write(f'## task{i}\n\n{comparisons[f"task{i}"]}\n\n')
# required read-back validation
with open(os.path.join(root,'scores.json'),encoding='utf-8') as f: check=json.load(f)
assert len(check)==40
print('Wrote scores.json and notes.md; JSON validation passed for 40 entries.')
