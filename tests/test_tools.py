import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from rfs_url import build,parse
class ToolsTest(unittest.TestCase):
    def test_international_url(self):
        u=build('international',{'region':'ap-southeast-3','locale':'zh-cn','templateUrl':'https://example.invalid/a b.zip','stackName':'demo web','stackDescription':'中文描述'}); self.assertTrue(u.startswith('https://console-intl.huaweicloud.com/rf/')); self.assertIn('stackName=demo+web',u); self.assertIn('%E4%B8%AD%E6%96%87%E6%8F%8F%E8%BF%B0',u)
    def test_partial_fields(self): self.assertIn('templateUrl=&stackName=&stackDescription=',build('international',{k:'' for k in ['region','locale','templateUrl','stackName','stackDescription']}))
    def test_parse(self):
        x=parse('https://console-intl.huaweicloud.com/rf/?region=ap-southeast-3&locale=zh-cn#/console/stack/stackCreate?templateUrl=https%3A%2F%2Fexample.invalid%2Fa.zip&stackName=demo&stackDescription=x'); self.assertTrue(x['valid']); self.assertEqual(x['site'],'international'); self.assertEqual(x['fields']['stackName'],'demo')
        self.assertFalse(parse('https://example.invalid/rf/#/console/stack/stackCreate')['valid'])
if __name__=='__main__': unittest.main()
