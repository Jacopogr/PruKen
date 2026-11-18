"""CPU checks for allocation decisions; no GPU or scheduler access."""
import unittest
from gpu_guard import select_gpu

GPUS='GPU-abc, NVIDIA H100 NVL, 95830\nGPU-def, NVIDIA H100 NVL, 95830'

class OwnershipTests(unittest.TestCase):
    def test_shared_idle_is_not_proof_of_ownership(self):
        with self.assertRaisesRegex(RuntimeError,'Exclusive'):
            select_gpu({'ngpus':1,'place':'free'},GPUS,'')
    def test_exclusive_allows_one_of_multiple_visible_devices(self):
        self.assertEqual(select_gpu({'ngpus':1,'place':'pack:excl'},GPUS,''),'GPU-abc')
    def test_existing_process_blocks_even_exclusive_request(self):
        with self.assertRaisesRegex(RuntimeError,'Existing compute'):
            select_gpu({'ngpus':1,'place':'excl'},GPUS,'GPU-abc, 1234')
    def test_no_matching_gpu(self):
        with self.assertRaisesRegex(RuntimeError,'No H100'):
            select_gpu({'ngpus':1,'place':'excl'},'GPU-abc, NVIDIA V100, 16000','')
    def test_wrong_allocation_size(self):
        with self.assertRaisesRegex(RuntimeError,'exactly one'):
            select_gpu({'ngpus':2,'place':'excl'},GPUS,'')

if __name__=='__main__': unittest.main()
