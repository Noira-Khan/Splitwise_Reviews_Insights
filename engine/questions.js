function discoveryQuestions(){
 const S=D.study
 const R=reviewed.filter(r=>r.about_shared_expense)
 const needs=R.filter(r=>r.unmet_need&&!['none','unclear'].includes(r.unmet_need.trim().toLowerCase()))
 const limit=needs.filter(r=>/unlimited entries|limit on adding|daily limit|per day|limit on daily|daily expense limit|transaction limit/i.test(r.unmet_need))
 const complaint=flag=>R.filter(r=>r.is_complaint===flag)
 const tool=arr=>arr.filter(r=>r.barriers.includes('tool_friction'))
 const entries=(name,list,field='evidence')=>`<details class="support"><summary>${esc(name)} · ${list.length}</summary><small>Saved study · AI summaries and tags unless marked as reviewer wording.</small><div class="text">${esc(list.map((r,i)=>[String(i+1)+'. '+r.id,(field!=='evidence'?r[field]+' · ':'')+(r.evidence||'No summary available'),D.quotes[r.id]?'Reviewer wording · '+D.quotes[r.id]:''].filter(Boolean).join('\n')).join('\n\n'))}</div></details>`
 const surveyLink=link('survey-questions','See the questionnaire →')
 const wrap=(i,h,answer,html,refs)=>`<details class="question" id="question-${i}"><summary><span class="qn">${String(i).padStart(2,'0')}</span><span><strong>${h}</strong><span class="answer">${answer}</span></span></summary><div class="qbody">${html}<small class="refs">${refs}</small></div></details>`
 const ask=t=>`<p class="ask"><b>Ask next</b> · ${t}</p>`
 const tagsYet=R.filter(r=>r.expected_next!=='unclear')
 return `<div class="eyebrow">Discovery questions</div><h1>What happens after someone adds a bill?</h1>
 <p>We compared 307 relevant Play Store reviews with 39 people’s most recent shared expenses. Eleven people used Splitwise. The others help us understand what happens across different tools.</p>
 <div class="hero"><div class="eyebrow">The clearest pattern · All tools</div><h2>Most groups with an open bill had already paid part of it.</h2>
 <div class="stats"><div><strong>23</strong>Still open</div><div><strong>20 of 23</strong>Partly paid</div><div><strong>15 of 20</strong>Reported a UPI payment marked received</div></div></div>
 <p class="note"><strong>What we’d investigate first</strong><br>When a group has started paying, can everyone tell what’s left? A missing bill, a share still owed and a payment nobody recorded each call for a different response. ${link('problem','Read the problem statement →')}</p>
 <div class="shortcuts">${link('question-8','Compare groups →')}${link('question-10','Check for bias →')}<button id="expandQs">Expand all</button></div>
 <small>Open a question for counts, examples and gaps. These findings use the original study with three accepted corrections. Testing a new review leaves them unchanged.</small>
 ${wrap(1,'Why do people log expenses? What do they expect next?','Keeping track of who owes what is the clearest stated reason.',`
 <blockquote>“We always know who owes what and when and also have a record of it.”<small>Housemates · Play Store review 4745c69746a7</small></blockquote>
 ${bar('Tagged as keeping track',17,307)}
 <p>The AI couldn’t identify a reason in the other 290 reviews. Only two reviews got an expectation tag. One suggested settling soon and one suggested waiting. Their saved summaries only describe entry limits, so we can’t verify either expectation.</p>
 <p>In the survey, S17 described a month-end routine. S32 wanted the group to divide the amount right away. We didn’t ask everyone what they expected at the moment of entry.</p>
 ${entries('Reviews about keeping track',R.filter(r=>r.why_added==='keep_count'),'why_added')}
 ${entries('Expectation tags to verify',tagsYet,'expected_next')}
 ${ask('When you added that bill, what did you expect the others to do, and by when?')}`, 'Review fields · why_added, expected_next. Survey · Q12–13. '+link('review-4745c69746a7','Read the review →'))}
 ${wrap(2,'Where does the group get stuck?','Partial payment was more common than no payment at all.',`
 ${bar('Fully settled',16,39)}${bar('Partly settled',20,39)}${bar('No settlement reported',3,39)}
 <p>Of the six open Splitwise expenses, five were partly settled. Two people described interrupted expense entry. A third mentioned a limit without saying which one.</p>
 <p>In another group, S16 had paid their own share but didn’t know whether everyone else had paid. That’s the distinction between finishing your part and closing the whole bill.</p>
 <p>These are snapshots of different groups. We don’t know how many people still owed money or how long each step took.</p>
 ${ask('Walk me through the last bill. When did the first payment arrive, and what was left after that?')}`, 'Survey · Q5, Q6, Q8, Q13. '+link('survey-cases','Read the six Splitwise cases →'))}
 ${wrap(3,'Why do some groups settle quickly while others wait?','Of 16 completed cases, 14 were reported as same day or within a week. The other two chose “1 to 4 weeks” or “Over a month”.',`
 <h3>Among 16 people who said everyone had settled</h3>
 ${['Same day','Within 7 days','1 to 4 weeks','Over a month'].map(x=>bar(x,S.settled_time[x],16)).join('')}
 <p>Fourteen selected either “Same day” or “Within 7 days”. S32 described dividing a purchase equally straight away. S23 credited their friendship. The two longer cases were a trip and a flatmate expense. Their answers don’t establish why they took longer.</p>
 <h3>Among 23 people who still had an open balance</h3>${chart('open_only')}
 <p>S17 said the flatmates clear bills at month-end. S44 hesitated to ask for money. One delay was planned, the other felt uncomfortable.</p>
 <div class="note"><strong>Why we can’t report a seven-day rate</strong><br>Eight people with open expenses answered the timing question. We used their status and left those times out. The survey didn’t establish exact entry dates or when the final share was recorded. An open expense may still be within its first week.</div>
 <p>The AI left speed unknown in 304 reviews. The other three were tagged slower, but the summaries mention a five-day withdrawal, an unspecified delay and an entry limit. None confirms that all shares took over seven days to settle.</p>
 ${entries('Timing tags to verify',R.filter(r=>r.speed_signal!=='unknown'),'speed_signal')}`, 'Survey · Q6, Q7, Q9, Q13. Review field · speed_signal. '+link('survey-open','Check the open cases →'))}
 ${wrap(4,'How do people pay, and what happens afterwards?','31 of 39 reported using UPI outside the split. Seven people said a payment went unmarked.',`
 ${bar('UPI outside the split',31,39)}${bar('Cash',3,39)}${bar('In-app split flow',1,39)}${bar('No answer',5,39)}
 <small>One person selected both cash and UPI. Each bar uses all 39 people.</small>
 <h3>What happened after UPI?</h3>${bar('Marked as received',24,31)}${bar('Left unmarked',7,31)}
 <p>Five of the seven people reporting an unmarked transfer still considered the expense fully settled. Conversely, 15 of 20 partly settled cases included a marked UPI payment. One transfer tells us little about everyone else’s share.</p>
 <p>Among 11 Splitwise respondents, eight reported external UPI, one used the in-app flow and two gave no answer. Seven of the eight UPI users selected “marked”. S41 also described a relative’s unmarked payment, so we kept that account separate from the checkbox counts.</p>
 <p>The AI couldn’t identify an action after payment in any of the 307 reviews.</p>`, 'Survey · Q5, Q6, Q8, Q13. Review field · after_settle_action. '+link('survey-upi','See the payment answers →'))}
 ${wrap(5,'Who pays upfront and who settles last?','We know who covered the bill. We don’t know who usually pays first or last.',`
 ${chart('q4_who_paid')}
 <p>Of the 13 people who paid the full bill, eight said the expense was still open. Four of those eight cited awkwardness. Paying the original bill and being the first person to repay a friend are different roles.</p>
 <p>Only four relevant reviews identified the writer as the payer. All 307 left the first and last person unspecified. The survey covered one expense per person, so it cannot establish habits.</p>
 ${entries('Reviews tagged as payer',R.filter(r=>r.role==='payer'))}
 ${ask('Without naming anyone, who covered the purchase, who repaid first, who paid last and was that typical?')}`, 'Survey · Q4, Q6, Q9. Review fields · role, pays_first_role, settles_last_role.')}
 ${wrap(6,'What do people check before trusting a balance?','Amounts and who took part were the two most common checks.',`
 ${['Amounts','Who took part','The split','Nothing'].map(x=>bar(x,S.checks[x],39)).join('')}
 <small>Multiple answers allowed. One person left this blank. One selected both “Amounts” and “Nothing”.</small>
 <p>25 of 39 rated their trust 4 or 5 out of 5. Even among the 23 open expenses, 13 gave a high rating. Only one person chose an uncertain balance as the main reason their expense stayed open.</p>
 <p>Trust in the calculation and knowing whether every bill has been added are separate questions. We measured the first. We still need to ask the second.</p>
 ${entries('Reviews tagged as doubting the balance',R.filter(r=>r.trust_signal==='doubts_balance'))}
 ${ask('What did you check the last time you saw a total? How did you know it included every bill?')}`, 'Survey · Q6, Q9, Q10a–b. Review field · trust_signal. '+surveyLink)}
 ${wrap(7,'How do people bring up money with each other?','Some ask directly. Others joke about it or say nothing.',`
 ${['Said in person','Messaged','Joked','Nothing'].map(x=>bar(x,S.talk[x],39)).join('')}
 <small>Respondents could select several answers. Three skipped this question. “Messaged” doesn’t tell us which app they used.</small>
 <blockquote>“Amount is still pending but asking is a bit awkward”<small>S44 · Friends · Describing the situation to the researcher</small></blockquote>
 <p>Four of the eight people who cited awkwardness also selected “Joked”. Two selected “Nothing”. Some written answers differ from the tick boxes, including S2 and S6. We can’t infer the exact words sent to a group.</p>
 <p>Only one reviewed Play Store item mentioned off-app communication. Friends had to text the writer to check Splitwise.</p>
 ${ask('What did you actually say, and was there anything you decided to leave out?')}`, 'Survey · Q9, Q11, Q13. Review field · off_app_talk. '+link('review-8391cb5e3ea2','Read the review →'))}
 ${wrap(8,'How do groups, sizes and amounts differ?','Seven of 12 expenses with friends were open, compared with four of 10 trip expenses.',`
 <label for="compareBy">Compare expenses by</label><select id="compareBy">${Object.keys(S.groups).map(x=>'<option>'+esc(x)+'</option>').join('')}</select><div id="compareRows"></div>
 <small>“Quick” means fully settled with “Same day” or “Within 7 days” selected. It’s a subset of settled. “Awkward” counts open cases only. Amounts are totals for the whole expense.</small>
 <p>Four of eight open expenses below ₹2,000 and four of 11 between ₹2,000 and ₹10,000 cited awkwardness. None of the four larger open expenses did. We can’t isolate ₹2,000–₹5,000 or draw a conclusion from four larger bills.</p>
 <p>All six open Splitwise groups had three or four people, but two other groups that size settled the same day. The sample includes only one couple and two colleague groups.</p>
 <p>The review data rarely gives enough detail to compare groups. Size is unclear in 288 of 307 reviews, amount in 305 and group type in 209.</p>`, 'Survey · Q2–Q7, Q9. One response describes one recent expense. '+surveyLink)}
 ${wrap(9,'What do people need help with?','The clearest repeated request is to finish entering expenses. The survey adds two more needs.',`
 <p><strong>Finish recording the bills.</strong> Of 45 populated need fields, five read “unclear”. Of the remaining 40, ${limit.length} directly mention adding more entries or relaxing limits. S36 had to use another app. S42 missed a chance to settle right away.</p>
 ${entries('See entry-limit requests',limit,'unmet_need')}
 <small>We searched the need field for limits on daily transactions or additions, more entries per day and unlimited entries. This narrower count differs from the 238 reviews mentioning any app friction.</small>
 <p><strong>Agree on when to settle.</strong> Eight open cases mentioned awkwardness. Three were waiting for a trip or month to end. Find out whether a date was agreed before treating a wait as a problem.</p>
 <p><strong>Know what is still owed.</strong> S16 couldn’t tell who else had paid. S41 described a relative paying outside the app. Check the payment record before anyone asks twice.</p>
 ${entries('All specific need summaries',needs,'unmet_need')}`, 'Review field · unmet_need. Survey · Q8, Q9 and Q13. '+link('problem','See the priorities →'))}
 ${wrap(10,'How did we account for people who settle quietly?','We kept reviews without complaints, then checked the stories of people who settled quickly.',`
 <h3>Reviews tagged with app friction</h3>
 ${[true,false].map(f=>bar(f?'Among complaints':'Among other reviews',tool(complaint(f)).length,complaint(f).length)).join('')}
 <p>Complaints make up 258 of 307 relevant reviews. The large gap above is why we don’t treat 238 mentions as a percentage of Splitwise users who have this problem.</p>
 ${entries('App friction outside complaints',tool(complaint(false)))}
 <h3>What would a complaint-only search miss?</h3>
 <p>Five of 14 people who reported settling quickly selected “Nothing” when asked what they said. So did six of the 23 people with open balances. Silence by itself doesn’t tell us whether a group is stuck.</p>
 <p>S25 described settling among flatmates without trouble. S32 described splitting a purchase equally straight away. We kept these examples alongside the complaints. We also kept all 16 fully settled cases in the comparison.</p>
 <p>Neither source is representative. We counted reviews and survey cases separately, checked partial payments against reported timing and kept unanswered fields visible. We didn’t weight the two samples together.</p>
 ${ask('For each delayed expense, compare a similar expense that settled quickly. Ask both groups when the last bill was added, when everyone paid and when they recorded it.')}`, 'Survey · Q6, Q7, Q11, Q13. Review fields · is_complaint and barriers. '+link('audit','See how the AI was checked →'))}
 <div class="shortcuts">${link('problem','Problem statement →')}${link('survey','Survey →')}${link('evidence-all','Review evidence →')}</div>`
}
function compareGroups(){
 const k=$('#compareBy').value
 const names={'2':'2 people','3-4':'3–4 people','5-8':'5–8 people','9 or more':'9+ people','Under 2,000 rupees':'Under ₹2k','2,000 to 10,000 rupees':'₹2k–10k','10,000 to 50,000 rupees':'₹10k–50k','Over 50,000 rupees':'Over ₹50k','In Splitwise App':'Splitwise'}
 $('#compareRows').innerHTML='<table><thead><tr><th>'+esc(k)+'</th><th>Total</th><th>Open</th><th>Settled</th><th>Quick</th><th>Awkward</th></tr></thead><tbody>'+Object.entries(D.study.groups[k]).map(([label,x])=>`<tr><th>${esc(names[label]||label)}</th><td>${x.n}</td><td>${x.open}</td><td>${x.settled}</td><td>${x.quick}</td><td>${x.awk}</td></tr>`).join('')+'</tbody></table>'
}
