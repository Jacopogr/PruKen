import copy
import unittest
from prepare import restore


class PromptTests(unittest.TestCase):
    def setUp(self):
        self.prompt = 'What word?\nReference OCR token: example\nAnswer the question using a single word or phrase.'
        self.base = dict(ocr=False, layers=[0,8,16,24,28], examples=[dict(
            source_index=0, question_id=1, image_id='image',
            source_prompt_with_ocr=self.prompt,
            prompt='What word?\nAnswer the question using a single word or phrase.',
            target_answer='example', groups=[dict(kind='uniform', tokens=[2,10,20,30])])])
        self.rows = [dict(question_id='image', text=self.prompt)]

    def test_only_prompt_changes_in_example(self):
        before = copy.deepcopy(self.base)
        result = restore(self.base, self.rows)
        self.assertEqual(self.base, before)
        self.assertTrue(result['ocr'])
        self.assertEqual(result['examples'][0]['prompt'], self.prompt)
        for key, value in self.base['examples'][0].items():
            if key != 'prompt': self.assertEqual(value, result['examples'][0][key])

    def test_reject_mismatched_official_prompt(self):
        self.rows[0]['text'] = self.prompt.replace('example','different')
        with self.assertRaises(AssertionError): restore(self.base,self.rows)

    def test_reject_wrong_source_image(self):
        self.rows[0]['question_id'] = 'other'
        with self.assertRaises(AssertionError): restore(self.base,self.rows)


if __name__ == '__main__': unittest.main()
