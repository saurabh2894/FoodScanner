"""Current-source synthetic controls, not photo OCR or label-accuracy evidence."""
from pathlib import Path
import json
import pytest
from foodscan.pipeline import analyse_text
from foodscan.normalise import normalise_ingredient
from foodscan.classify import lookup
ROOT=Path(__file__).resolve().parent.parent
M=json.loads((ROOT/'evaluation/nalt_names_12/admission.json').read_text())
ALIASES=[(a['name'],a['target']) for a in M['aliases']]
NAMES=[r['term'] for r in M['new_foods']]
FORMS=['{t}','Raw {t}','Fresh {t}','Frozen {t}','Dried {t}','Roasted {t}','Salted {t}','Sugared {t}','{t} (Salt)','{t} (Sugar)','{t} (Brine)','{t} (XQ9)','{t} powder','100% {t} powder','Whole {t} powder','{t} powder (100% Rice)','{t} powder (Sugar)','{t} butter','{t} flour','{t} oil','{t} extract','{t} juice','{t} solids','{t} protein isolate','Mango ({t} Powder)','Mango (100% {t} Powder)','Cashew Nuts ({t} Powder)','Cashew Nuts (100% {t} Powder)','{t} (Milk Powder)','{t} (Banana Powder)','{t} (100% Rice, Banana Powder)','Hydrogenated {t}','Interesterified {t}','{t} (Rice)','{t} (Palm, Salt)']
def result(t):
 a=analyse_text('Ingredients: '+t+'.',source='text')
 return a.group if a.answered else None

@pytest.mark.parametrize('name',NAMES)
@pytest.mark.parametrize('form',['{t}','Raw {t}','Fresh {t}','Frozen {t}','Dried {t}','Roasted {t}'])
def test_new_plain_food_and_named_minimal_processes(name,form):
 assert result(form.format(t=name))==1

@pytest.mark.parametrize('name',NAMES)
@pytest.mark.parametrize('form',['Salted {t}','{t} (Salt)','{t} (Sugar)','{t} (Brine)','{t}, Salt','{t}, Sugar'])
def test_new_food_item_own_additions_are_group_three_not_plain_food(name,form):
 assert result(form.format(t=name))==3

@pytest.mark.parametrize('name',NAMES)
@pytest.mark.parametrize('form',['Sugared {t}','Brined {t}','Canned {t}','{t} (Canned)','Oil Roasted {t}','{t} powder','{t} powder (100% Rice)','100% {t} (Banana Powder)','{t} extract','{t} oil','{t} butter','{t} flour','{t} juice','{t} (XQ9)'])
def test_unproved_products_and_borrowed_composition_remain_abstentions(name,form):
 assert result(form.format(t=name)) is None

@pytest.mark.parametrize('name',[n for n in NAMES if True])
@pytest.mark.parametrize('form',['100% {t} powder','Whole {t} powder','{t} powder (100% {t})'])
def test_explicit_same_food_only_powder_keeps_named_grinding_scope(name,form):
 assert result(form.format(t=name))==1

@pytest.mark.parametrize('name',NAMES)
def test_existing_protein_isolate_marker_remains_a_separate_marker(name):
 assert result(name+' protein isolate')==4

# oils-24b: shea butter retired from this historical hold (the hold said extracted butter inherits no kernel placement; FSSAI 2.2.4 item 12 plus the FAO Group 2 process definition now place it directly).
@pytest.mark.parametrize('name',[h for h in M['held'] if h.lower()!='shea butter'])
def test_no_other_prior_hold_is_lifted(name):
 if name=='coconut':
  assert result(name)==1  # UPDATED (label-terms-m7, owner-approved placement batch 2026-12-07): bare coconut lifted to a nut_seed row (FAO Group 1 tree nuts and oil-rich seeds clause, class-instance, FDC 170169); coconut oil, milk, flour, powder and water forms stay held.
  return
 if name=='arrowroot':
  assert result(name)==2  # general-25f: FSSAI 2.4.14(1) defines arrowroot as the purified starch; FAO Group 2 starches. The old hold covered the raw-root/vegetable reading, which stays unaliased.
  return
 if name in ['celery', 'scallions', 'spring onions', 'tamarind']:  # tamarind-24: plain tamarind lifted (FAO Group 1 fruit class, FSSAI 2.3.49, FDC 167763); pulp/paste/concentrate/powder forms still abstain; see tests/test_tamarind_24.py
  assert result(name)==1  # Independently sourced slice14 lift; older manifest retained.
  return
 if name in ['greengram', 'blackgram', 'mungo beans', 'mungobeans', 'catjang peas', 'haricot beans', 'mungbeans', 'urd beans']:
  assert result(name)==1  # Source-backed slice13 lift; historical manifest retained.
  return
 assert result(name) is None

@pytest.mark.parametrize('name',['swiss chard','groundnut oil','flaxseed oil','coconut oil','sunflower oil','soybean oil','corn oil','portabella mushrooms','crimini mushrooms','lettuce','tomato'])
def test_existing_supported_names_keep_their_normalisation_and_group(name):
 assert normalise_ingredient(name).name==name
 assert result(name)==(2 if name.endswith('oil') else 1)


def test_independent_food_names_are_not_forced_into_nalt_synonym_aliases():
 assert len(M['new_foods'])==3 and M['aliases']==[]
 for row in M['new_foods']:
  assert row['inference_level'].startswith('class-instance')
  assert 'not named' in row['source'] and 'Not a strong marker' in row['source']

@pytest.mark.parametrize('name',NAMES)
def test_new_canonical_names_are_not_corrupted(name):
 assert normalise_ingredient(name).name==name

@pytest.mark.parametrize('name',['blackberries','boysenberries','black currants','red currants','black raisin'])
def test_existing_related_fruits_remain_supported(name):
 assert result(name)==1


@pytest.mark.parametrize('text,expected',[('red currants powder',None),('100% red currants powder',1),('Whole red currants powder',1),('red currants powder (100% Rice)',None),('red currants powder (100% red currants)',1),('red currants powder (Sugar)',3),('Mango (red currants Powder)',None),('Mango (100% red currants Powder)',1)])
def test_reviewed_red_currant_powder_route_keeps_composition_conditions(text,expected):
 assert result(text)==expected
