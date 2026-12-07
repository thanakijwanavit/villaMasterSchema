#!/usr/bin/env python
# coding: utf-8




# In[1]:


import jsonschema, yaml, json, unittest
from jsonschema.exceptions import ValidationError
from nicHelper.wrappers import add_method


# # Unit test for schema

# ## define test data folder

# In[2]:


dataFolder = 'testData' # data folder


# ## load schema

# In[3]:


with open(f'./order.yaml', 'r')as f: # load the schema
    schema = yaml.load(f.read(), Loader=yaml.FullLoader)

print(schema)


# ## create unit test object

# In[4]:


class TestValidation(unittest.TestCase):
    def setUp(self):
        with open(f'./order.yaml', 'r')as f: # load the schema
            self.schema = yaml.load(f.read(), Loader=yaml.FullLoader)
        self.dataFolder = 'testData' # data folder


# ### good sample case

# In[5]:


@add_method(TestValidation)
def testPassingGoodSample(self):
    # good sample
    with open(f'./{self.dataFolder}/goodSample.json','r')as f:
        goodItem = json.load(f)
    
    try:
        jsonschema.validate(goodItem,self.schema)
    except ValidationError as e:
        self.fail(f'goodSample.json should be valid: {e.message}')


# ### bad case

# #### wrong type

# In[6]:


@add_method(TestValidation)
def testWrongType(self):
    with open(f'./{self.dataFolder}/wrongType.json','r')as f:
        badItem = json.load(f)
    with self.assertRaises(ValidationError):
        jsonschema.validate(badItem,self.schema)
    # wrongType.json also lacks some required shipping fields; since
    # jsonschema 4.22, validate() raises one of those errors first,
    # so look for the orderId type error among all the errors
    validator = jsonschema.validators.validator_for(self.schema)(self.schema)
    messages = [e.message for e in validator.iter_errors(badItem)]
    self.assertIn("1234 is not of type 'string'", messages,
                  f'wrong error messages {messages}, should include 1234 is not type string')


# #### extraneous column

# In[7]:


@add_method(TestValidation)
def testExtraColumn(self):
    # extra top-level keys are allowed: order.yaml keeps
    # "additionalProperties: false" commented out on purpose,
    # so extraCol.json (goodSample.json plus one unknown key) must validate
    with open(f'./{self.dataFolder}/extraCol.json','r')as f:
        extraItem = json.load(f)
    try:
        jsonschema.validate(extraItem,self.schema)
    except ValidationError as e:
        self.fail(f'extraCol.json should be valid, extra top-level keys are allowed: {e.message}')


# ### order source

# In[ ]:


@add_method(TestValidation)
def testNullOrderSource(self):
    # orderSource is typed string or null, so null must validate like the
    # listed sources do, and any other value must still be rejected
    with open(f'./{self.dataFolder}/goodSample.json','r')as f:
        item = json.load(f)
    for source in [None, 'WEB', 'LINE', 'SALETOOL', 'APP']:
        item['orderSource'] = source
        try:
            jsonschema.validate(item,self.schema)
        except ValidationError as e:
            self.fail(f'orderSource {source!r} should be valid: {e.message}')
    item['orderSource'] = 'NOT_A_SOURCE'
    with self.assertRaises(ValidationError) as cm:
        jsonschema.validate(item,self.schema)
    self.assertEqual(list(cm.exception.path), ['orderSource'],
                     f'wrong error for an unknown orderSource: {cm.exception.message}')


# In[8]:


suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestValidation)
result = unittest.TextTestRunner().run(suite)
if not result.wasSuccessful():
    raise SystemExit(1) # a failed test must fail the CI step


# In[9]:


try:
    get_ipython().system('jupyter nbconvert --to script tester.ipynb')
except:
    pass


# In[ ]:





# In[ ]:





# In[ ]:




