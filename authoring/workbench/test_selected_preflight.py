import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import fitz

spec=importlib.util.spec_from_file_location('selected',Path(__file__).with_name('preflight-selected.py'))
selected=importlib.util.module_from_spec(spec);spec.loader.exec_module(selected)


class SelectedPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        pdf=self.root/'resume.pdf'
        with fitz.open() as doc:
            doc.new_page().insert_text((50,50),'Daniel\nPaid review work and academic research.')
            doc.save(pdf)
        sha=hashlib.sha256(pdf.read_bytes()).hexdigest()
        receipt={'sha256':sha,'pageCount':1,'independent':True,'factualStatus':'passed','visualStatus':'passed','uid':'role1','reviewer':'reviewer','author':'writer','receiptId':'test','candidateEvidenceRef':'fixture','vacancyEvidenceRef':'fixture','pdfPagesInspected':[1],'substantiveResumeStatus':'passed'}
        self.receipt=self.root/'receipt.json';self.receipt.write_text(json.dumps(receipt))
        self.body=self.root/'email.txt';self.body.write_text('Hi team,\nMy resume is attached.\n'+selected.writing.CLOSING)
        self.selection={'uid':'role1','employer':'Example','requisition':'123','destination':'verified@example.test','channel':'email','strongFit':False,'requiresOwnerApproval':False,'items':[{'kind':'resume','path':str(pdf),'sha256':sha,'reviewReceipt':str(self.receipt)},{'kind':'email','path':str(self.body),'sha256':selected.digest(self.body.read_bytes())}]}

    def review(self):
        return {'packetSHA256':selected.inspect(self.selection)['packetSHA256'],'reviewer':'independent','evidenceRef':'fixture','selectedPayloadMatches':True,'roleEvidenceChecked':True,'employerRequestsChecked':True,'resumeCompleteBalanced':True,'allRenderedPagesReviewed':True}

    def test_requires_review_then_passes_bound_selection(self):
        self.assertEqual(selected.inspect(self.selection)['status'],'content-checked-review-required')
        self.assertEqual(selected.preflight(self.selection,self.review())['status'],'preflight-passed')

    def test_body_change_invalidates_selection(self):
        self.body.write_text('Changed')
        with self.assertRaisesRegex(ValueError,'bytes changed'):selected.inspect(self.selection)

    def test_attachment_change_invalidates_selection(self):
        Path(self.selection['items'][0]['path']).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'bytes changed'):selected.inspect(self.selection)

    def test_recipient_change_invalidates_review(self):
        review=self.review();self.selection['destination']='different@example.test'
        with self.assertRaisesRegex(ValueError,'Manual review'):selected.preflight(self.selection,review)

    def test_advertised_pay_and_numeric_pay_rejected(self):
        for sentence in ['Your advertised pay is within my expectations.','The advertised hourly rate is within my expectations.','I seek CAD55,000 annual base.']:
            self.body.write_text(sentence+'\n'+selected.writing.CLOSING);self.selection['items'][1]['sha256']=selected.digest(self.body.read_bytes())
            with self.assertRaisesRegex(ValueError,'routine'):selected.inspect(self.selection)

    def test_technical_visual_pass_not_substantive_review(self):
        receipt=json.loads(self.receipt.read_text());receipt.pop('substantiveResumeStatus');self.receipt.write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError,'completeness'):selected.inspect(self.selection)

    def test_wrong_vacancy_receipt_rejected(self):
        receipt=json.loads(self.receipt.read_text());receipt['uid']='other';self.receipt.write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError,'another vacancy'):selected.inspect(self.selection)

    def test_strong_fit_requires_exact_owner_approval(self):
        cover=self.root/'cover.txt';cover.write_text('Hi team,\nResearch experience supports the duties.\n'+selected.writing.CLOSING)
        self.selection['items'].append({'kind':'inline-cover','path':str(cover),'sha256':selected.digest(cover.read_bytes())});self.selection['strongFit']=True;self.selection['requiresOwnerApproval']=True
        review=self.review()
        with self.assertRaisesRegex(ValueError,'Daniel approval'):selected.preflight(self.selection,review)
        approval={'packetSHA256':review['packetSHA256'],'approved':True,'userMessageRef':'fixture explicit packet approval'}
        self.assertEqual(selected.preflight(self.selection,review,approval)['status'],'preflight-passed')

    def test_strong_fit_does_not_reinstate_removed_owner_hold(self):
        cover=self.root/'cover.txt';cover.write_text('Research evidence.\n'+selected.writing.CLOSING)
        self.selection['items'].append({'kind':'inline-cover','path':str(cover),'sha256':selected.digest(cover.read_bytes())})
        self.selection['strongFit']=True
        self.assertEqual(selected.preflight(self.selection,self.review())['status'],'preflight-passed')

    def test_form_answer_requires_bound_question(self):
        answer=self.root/'answer.txt';answer.write_text('55000');source=self.root/'source.txt';source.write_text('Expected annual salary?')
        self.selection['items'].append({'kind':'form-answer','path':str(answer),'sha256':selected.digest(answer.read_bytes()),'employerRequest':{'path':str(source),'sha256':selected.digest(source.read_bytes()),'question':'Expected annual salary?'}})
        selected.inspect(self.selection);source.write_text('No question')
        with self.assertRaisesRegex(ValueError,'bytes changed'):selected.inspect(self.selection)

    def test_combined_actual_pdf_requires_reviewed_page_roles(self):
        packet=self.root/'combined.pdf'
        with fitz.open(self.selection['items'][0]['path']) as doc:
            page=doc.new_page()
            font=Path(__file__).resolve().parents[2]/'dist/assets/fonts/LibreFranklin.ttf'
            page.insert_text((50,50),'Hi team,\nResearch experience.\n'+selected.writing.CLOSING,fontname='FixtureLibre',fontfile=str(font))
            doc.save(packet)
        receipt=json.loads(self.receipt.read_text());receipt.update(sha256=selected.digest(packet.read_bytes()),pageCount=2,pdfPagesInspected=[1,2],resumePages=[1],coverPages=[2]);self.receipt.write_text(json.dumps(receipt))
        self.selection['channel']='portal';self.selection['items']=[{'kind':'combined-packet','path':str(packet),'sha256':receipt['sha256'],'reviewReceipt':str(self.receipt),'resumePages':[1],'coverPages':[2]}]
        self.assertEqual(selected.preflight(self.selection,self.review())['status'],'preflight-passed')
        self.selection['items'][0]['coverPages']=[1,2]
        with self.assertRaisesRegex(ValueError,'exactly once'):selected.inspect(self.selection)


    def test_preserved_sample_requires_exact_source_pages_and_independent_review(self):
        source=self.root/'original.pdf'
        with fitz.open() as doc:
            doc.new_page().insert_text((50,50),'Historical academic excerpt; original wording and citations.')
            doc.new_page().insert_text((50,50),'AI-assisted historical work. Disclosure retained.')
            doc.save(source)
        sample=self.root/'sample.pdf'
        with fitz.open(source) as original, fitz.open() as doc:
            doc.insert_pdf(original,from_page=1,to_page=1);doc.save(sample)
        receipt=json.loads(self.receipt.read_text());receipt['sha256']=selected.digest(sample.read_bytes())
        receipt_path=self.root/'sample-review.json';receipt_path.write_text(json.dumps(receipt))
        item={'kind':'preserved-sample','path':str(sample),'sha256':receipt['sha256'],'reviewReceipt':str(receipt_path),'preservedSource':{'path':str(source),'sha256':selected.digest(source.read_bytes())},'sourcePages':[2]}
        self.selection['items'].append(item)
        self.assertEqual(selected.preflight(self.selection,self.review())['status'],'preflight-passed')
        item['sourcePages']=[1]
        with self.assertRaisesRegex(ValueError,'differs'):selected.inspect(self.selection)
        item['sourcePages']=[2];item['preservedSource']['sha256']='wrong'
        with self.assertRaisesRegex(ValueError,'bytes changed'):selected.inspect(self.selection)
        item['preservedSource']['sha256']=selected.digest(source.read_bytes());receipt['visualStatus']='failed';receipt_path.write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError,'review'):selected.inspect(self.selection)


    def critical_profile(self, expiry='2099-02-23'):
        path=self.root/'candidate.json'
        path.write_text(json.dumps({'facts':[
            {'id':'workPermitType','value':'open','status':'confirmed'},
            {'id':'workPermitExpiryDate','value':expiry,'status':'confirmed'},
            {'id':'futureSponsorship','value':'no','status':'user-saved'}, {'id':'workPermitWorkRestrictions','value':'none','status':'user-confirmed'}]}))
        return {'path':str(path),'sha256':selected.digest(path.read_bytes())}

    def critical_answer(self, question, answer, kind, profile):
        n=len(self.selection['items']);path=self.root/f'critical-{n}.txt';path.write_text(answer)
        source=self.root/f'critical-source-{n}.txt';source.write_text(question)
        item={'kind':'form-answer','path':str(path),'sha256':selected.digest(path.read_bytes()),'employerRequest':{'path':str(source),'sha256':selected.digest(source.read_bytes()),'question':question}}
        self.selection['items'].append(item)
        self.selection['criticalFactsRequired']=True
        check={'answerPath':str(path),'answerSHA256':item['sha256'],'kind':kind,'country':'Canada','candidateProfile':profile}
        self.selection.setdefault('criticalAnswerChecks',[]).append(check)
        return item,check

    def test_critical_current_eligibility_no_is_blocked(self):
        self.critical_answer('Are you legally eligible to work in Canada?*','No','current_canada_work_eligibility',self.critical_profile())
        with self.assertRaisesRegex(ValueError,'conflicts with bound'):selected.inspect(self.selection)

    def test_critical_current_yes_permit_yes_sponsorship_no_stay_separate(self):
        profile=self.critical_profile()
        self.critical_answer('Are you legally eligible to work in Canada?*','Yes','current_canada_work_eligibility',profile)
        self.critical_answer('Do you require a work permit or visa to work in Canada?','Yes','current_canada_work_permit_required',profile)
        self.critical_answer('Will you require employer sponsorship now or in the future?','No','employer_sponsorship',profile)
        review=self.review()
        with self.assertRaisesRegex(ValueError,'Independent critical'):selected.preflight(self.selection,review)
        review['criticalAnswersReviewed']=True
        result=selected.preflight(self.selection,review)
        self.assertEqual(result['criticalAnswers']['checkedAnswers'],3)

    def test_critical_permit_and_sponsorship_inverse_answers_are_blocked(self):
        for question,answer,kind in [('Do you require a work permit to work in Canada?','No','current_canada_work_permit_required'),('Will you require employer sponsorship now or in the future?','Yes','employer_sponsorship')]:
            with self.subTest(kind=kind):
                self.selection['items']=self.selection['items'][:2];self.selection['criticalAnswerChecks']=[]
                self.critical_answer(question,answer,kind,self.critical_profile())
                with self.assertRaisesRegex(ValueError,'conflicts with bound'):selected.inspect(self.selection)

    def test_critical_missing_question_binding_is_blocked(self):
        self.critical_answer('Are you legally authorized to work in Canada?','Yes','current_canada_work_eligibility',self.critical_profile())
        self.selection['criticalAnswerChecks']=[]
        with self.assertRaisesRegex(ValueError,'missing critical-answer'):selected.inspect(self.selection)

    def test_critical_expired_permit_cannot_supply_current_yes(self):
        self.critical_answer('Are you legally eligible to work in Canada?','Yes','current_canada_work_eligibility',self.critical_profile('2000-01-01'))
        with self.assertRaisesRegex(ValueError,'expiry has passed'):selected.inspect(self.selection)

    def test_critical_compound_question_cannot_use_simple_eligibility(self):
        self.critical_answer('Are you legally eligible to work in Canada without future sponsorship?','Yes','current_canada_work_eligibility',self.critical_profile())
        with self.assertRaisesRegex(ValueError,'Compound'):selected.inspect(self.selection)

    def test_critical_profile_tamper_is_blocked(self):
        profile=self.critical_profile()
        self.critical_answer('Are you legally eligible to work in Canada?','Yes','current_canada_work_eligibility',profile)
        Path(profile['path']).write_text('{}')
        with self.assertRaisesRegex(ValueError,'source bytes changed'):selected.inspect(self.selection)

    def test_critical_manual_cannot_override_plain_current_question(self):
        _,check=self.critical_answer('Are you legally eligible to work in Canada?','No','source_specific',self.critical_profile())
        with self.assertRaisesRegex(ValueError,'cannot use another'):selected.inspect(self.selection)

    def test_critical_source_specific_requires_bound_quote(self):
        _,check=self.critical_answer('Are you authorized to work permanently in Canada?','No','source_specific',self.critical_profile())
        source=self.root/'confirmation.txt';source.write_text('Temporary authorization ends on the printed expiry date.')
        check.update(scopeResolved=True,candidateEvidence={'path':str(source),'sha256':selected.digest(source.read_bytes()),'quote':source.read_text()},expectedChoice='no',reviewReason='This exact question asks about permanent status; the evidence establishes temporary authorization only.')
        self.assertEqual(selected.inspect(self.selection)['criticalAnswers']['checkedAnswers'],1)
        check['candidateEvidence']['quote']='Unstated claim'
        with self.assertRaisesRegex(ValueError,'exact candidate-evidence quote'):selected.inspect(self.selection)


    def test_critical_common_can_work_wording_cannot_skip_review(self):
        for q in ['Can you work in Canada?','Are you able to work in Canada?','Are you permitted to work in Canada?']:
            with self.subTest(question=q):
                self.selection['items']=self.selection['items'][:2];self.selection['criticalAnswerChecks']=[]
                self.critical_answer(q,'No','source_specific',self.critical_profile())
                self.selection['criticalAnswerChecks']=[]
                with self.assertRaisesRegex(ValueError,'missing critical-answer'):selected.inspect(self.selection)

    def test_critical_qualified_yes_is_not_collapsed_into_yes(self):
        self.critical_answer('Are you legally eligible to work in Canada?','Yes, but only if sponsored','current_canada_work_eligibility',self.critical_profile())
        with self.assertRaisesRegex(ValueError,'exact Yes or No'):selected.inspect(self.selection)

    def test_critical_employer_obtaining_permit_is_not_current_permit_need(self):
        self.critical_answer('Do you require the employer to obtain a work permit for Canada?','Yes','current_canada_work_permit_required',self.critical_profile())
        with self.assertRaisesRegex(ValueError,'separate from sponsorship'):selected.inspect(self.selection)

    def test_critical_canadian_sponsorship_answer_cannot_be_reused_for_us(self):
        _,check=self.critical_answer('Will you require sponsorship to work in the United States?','No','employer_sponsorship',self.critical_profile())
        check['country']='US'
        with self.assertRaisesRegex(ValueError,'Canadian country context'):selected.inspect(self.selection)

    def test_critical_unrecognized_fact_status_is_not_confirmed(self):
        profile=self.critical_profile();p=Path(profile['path']);d=json.loads(p.read_text());d['facts'][0]['status']='unsupported';p.write_text(json.dumps(d));profile['sha256']=selected.digest(p.read_bytes())
        self.critical_answer('Are you legally eligible to work in Canada?','Yes','current_canada_work_eligibility',profile)
        with self.assertRaisesRegex(ValueError,'Unconfirmed candidate fact'):selected.inspect(self.selection)


    def test_critical_source_specific_permit_date_uses_exact_text(self):
        _,check=self.critical_answer('What is your work permit expiry date?','2099-02-23','source_specific',self.critical_profile())
        source=self.root/'expiry-source.txt';source.write_text('The printed permit expiry is 2099-02-23.')
        check.update(scopeResolved=True,candidateEvidence={'path':str(source),'sha256':selected.digest(source.read_bytes()),'quote':source.read_text()},expectedAnswer='2099-02-23',reviewReason='Exact confirmed expiry; no inferred start date.')
        self.assertEqual(selected.inspect(self.selection)['criticalAnswers']['checkedAnswers'],1)
        check['expectedAnswer']='2099-02-24'
        with self.assertRaisesRegex(ValueError,'conflicts with bound'):selected.inspect(self.selection)

    def test_critical_added_availability_condition_is_not_plain_current_eligibility(self):
        self.critical_answer('Are you legally eligible to work in Canada and available full time?','Yes','current_canada_work_eligibility',self.critical_profile())
        with self.assertRaisesRegex(ValueError,'Compound'):selected.inspect(self.selection)


    def test_critical_duplicate_answer_path_cannot_hide_another_question(self):
        item,_=self.critical_answer('Are you legally eligible to work in Canada?','Yes','current_canada_work_eligibility',self.critical_profile())
        other=copy.deepcopy(item);q=self.root/'other-question.txt';q.write_text('Expected annual salary?');other['employerRequest']={'path':str(q),'sha256':selected.digest(q.read_bytes()),'question':q.read_text()}
        self.selection['items'].append(other)
        with self.assertRaisesRegex(ValueError,'unique answer file'):selected.inspect(self.selection)


    def test_critical_retains_exact_supported_employer_yes_labels(self):
        for value in ['Yes, with a Work Permit','Yes, I possess a temporary work permit','Yes - for any employer in Canada','Yes/Oui','Yes, I am eligible to work in Canada.']:
            with self.subTest(value=value):
                self.selection['items']=self.selection['items'][:2];self.selection['criticalAnswerChecks']=[]
                self.critical_answer('Are you legally eligible to work in Canada?',value,'current_canada_work_eligibility',self.critical_profile())
                self.assertEqual(selected.inspect(self.selection)['criticalAnswers']['checkedAnswers'],1)

    def test_critical_ongoing_no_cannot_be_inferred_from_expiry(self):
        _,check=self.critical_answer('Are you legally eligible to work in Canada on an ongoing basis without requiring employer sponsorship or visa support?','No','source_specific',self.critical_profile())
        source=self.root/'finite.txt';source.write_text('Open work permit expires 2099-02-23.')
        check.update(scopeResolved=True,candidateEvidence={'path':str(source),'sha256':selected.digest(source.read_bytes()),'quote':source.read_text()},expectedAnswer='No',reviewReason='A finite expiry alone does not resolve what ongoing means.')
        with self.assertRaisesRegex(ValueError,'cannot be inferred from permit expiry'):selected.inspect(self.selection)

    def test_critical_unresolved_manual_scope_is_a_hold(self):
        _,check=self.critical_answer('Can you work in Canada?','No','source_specific',self.critical_profile())
        check['scopeResolved']=False
        with self.assertRaisesRegex(ValueError,'must stay on hold'):selected.inspect(self.selection)


    def test_critical_user_confirmed_ongoing_yes_is_bound_and_no_cannot_override(self):
        profile=self.critical_profile();p=Path(profile['path']);v=json.loads(p.read_text());v['facts'].append({'id':'standingOngoingAnswer','value':'Yes','status':'user-confirmed'});p.write_text(json.dumps(v));profile['sha256']=selected.digest(p.read_bytes())
        item,check=self.critical_answer('Are you legally eligible to work in Canada on an ongoing basis without requiring employer sponsorship or visa support?','Yes','source_specific',profile)
        evidence=self.root/'standing-reply.txt';evidence.write_text('For this Canadian eligibility question always say YES. I do not require sponsorship in future.')
        binding={'path':str(evidence),'sha256':selected.digest(evidence.read_bytes()),'quote':evidence.read_text()}
        check.update(scopeResolved=True,candidateFactId='standingOngoingAnswer',candidateEvidence=binding,expectedAnswer='Yes',reviewReason='Direct user standing answer resolves this question; no expiry-based negative inference.',scopeResolution=dict(binding,kind='candidate_standing_answer'))
        self.assertEqual(selected.inspect(self.selection)['criticalAnswers']['checkedAnswers'],1)
        Path(item['path']).write_text('No');item['sha256']=selected.digest(Path(item['path']).read_bytes());check['answerSHA256']=item['sha256'];check['expectedAnswer']='No'
        with self.assertRaisesRegex(ValueError,'explicit candidate fact'):selected.inspect(self.selection)

    def test_critical_pronoun_us_is_not_the_foreign_country_US(self):
        self.critical_answer('Will you require us to provide employer sponsorship now or in the future?','No','employer_sponsorship',self.critical_profile())
        self.assertEqual(selected.inspect(self.selection)['criticalAnswers']['checkedAnswers'],1)

    def test_critical_cli_required_mode_rejects_legacy_selection(self):
        import subprocess,sys
        path=self.root/'legacy-selection.json';path.write_text(json.dumps(self.selection))
        run=subprocess.run([sys.executable,str(Path(__file__).with_name('preflight-selected.py')),str(path),'--require-critical-answers'],capture_output=True,text=True)
        self.assertEqual(run.returncode,2)
        self.assertIn('criticalFactsRequired=true',run.stderr)


if __name__=='__main__':unittest.main()
