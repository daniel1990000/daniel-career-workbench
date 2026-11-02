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


if __name__=='__main__':unittest.main()
