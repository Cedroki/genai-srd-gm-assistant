# Results (run 20261204-193522)

40 cases x 3 trials x levels [np.int64(0), np.int64(1), np.int64(2), np.int64(3)], generator gpt-4.1-mini, judge gpt-4.1.

## Main table (mean over all trials)

|                           | 0      | 1      | 2      | 3      |
|:--------------------------|:-------|:-------|:-------|:-------|
| Accuracy (all)            | 70.0%  | 79.2%  | 95.8%  | 93.3%  |
| Accuracy answerable       | 85.0%  | 96.7%  | 96.7%  | 95.0%  |
| Accuracy multi-step       | 33.3%  | 33.3%  | 93.3%  | 96.7%  |
| Correct abstention        | 53.3%  | 100.0% | 93.3%  | 73.3%  |
| Clarification (ambiguous) | 100.0% | 80.0%  | 100.0% | 100.0% |
| False abstention          | 14.4%  | 11.1%  | 0.0%   | 0.0%   |
| Recall@5                  | -      | 93.1%  | 90.8%  | 82.8%  |
| Correct citations         | -      | 96.0%  | 88.5%  | 82.8%  |
| Faithfulness              | -      | 96.2%  | 93.4%  | 88.0%  |
| pass^3 (all 3 trials)     | 65.0%  | 72.5%  | 90.0%  | 90.0%  |
| Tokens / request          | 235    | 1272   | 2270   | 5431   |
| Latency (s)               | 1.30   | 1.30   | 2.46   | 3.69   |
| Cost / 100 requests ($)   | 0.015  | 0.056  | 0.099  | 0.229  |

## Multi-step task success

|   Level | pass@1 (mean)   | pass^3   |   tool calls / request |
|--------:|:----------------|:---------|-----------------------:|
|       0 | 33.3%           | 20.0%    |                   0    |
|       1 | 33.3%           | 20.0%    |                   0    |
|       2 | 93.3%           | 80.0%    |                   1.87 |
|       3 | 96.7%           | 90.0%    |                   2.23 |

## Case-by-case comparison (success rate over 3 trials)

| Comparison   |   Improved cases |   Degraded cases |   Unchanged | Improved                                    | Degraded      |
|:-------------|-----------------:|-----------------:|------------:|:--------------------------------------------|:--------------|
| L0 -> L1     |                7 |                3 |          30 | D02, D07, D13, M03, N01, N03, N04           | A02, A04, M01 |
| L1 -> L2     |                9 |                1 |          30 | A02, A04, M01, M02, M03, M05, M06, M07, M09 | N04           |
| L2 -> L3     |                1 |                2 |          37 | M08                                         | D13, N05      |

## Per-case success rate

| case_id   |    0 |    1 |    2 |    3 |
|:----------|-----:|-----:|-----:|-----:|
| A01       | 1    | 1    | 1    | 1    |
| A02       | 1    | 0.33 | 1    | 1    |
| A03       | 1    | 1    | 1    | 1    |
| A04       | 1    | 0.67 | 1    | 1    |
| A05       | 1    | 1    | 1    | 1    |
| D01       | 1    | 1    | 1    | 1    |
| D02       | 0    | 1    | 1    | 1    |
| D03       | 1    | 1    | 1    | 1    |
| D04       | 1    | 1    | 1    | 1    |
| D05       | 1    | 1    | 1    | 1    |
| D06       | 1    | 1    | 1    | 1    |
| D07       | 0    | 1    | 1    | 1    |
| D08       | 1    | 1    | 1    | 1    |
| D09       | 1    | 1    | 1    | 1    |
| D10       | 1    | 1    | 1    | 1    |
| D11       | 1    | 1    | 1    | 1    |
| D12       | 1    | 1    | 1    | 1    |
| D13       | 0    | 0.33 | 0.33 | 0    |
| D14       | 1    | 1    | 1    | 1    |
| D15       | 1    | 1    | 1    | 1    |
| D16       | 1    | 1    | 1    | 1    |
| D17       | 1    | 1    | 1    | 1    |
| D18       | 1    | 1    | 1    | 1    |
| D19       | 1    | 1    | 1    | 1    |
| D20       | 1    | 1    | 1    | 1    |
| M01       | 0.33 | 0    | 1    | 1    |
| M02       | 0    | 0    | 0.67 | 0.67 |
| M03       | 0.33 | 0.67 | 1    | 1    |
| M04       | 1    | 1    | 1    | 1    |
| M05       | 0    | 0    | 1    | 1    |
| M06       | 0    | 0    | 1    | 1    |
| M07       | 0    | 0    | 1    | 1    |
| M08       | 0.67 | 0.67 | 0.67 | 1    |
| M09       | 0    | 0    | 1    | 1    |
| M10       | 1    | 1    | 1    | 1    |
| N01       | 0.67 | 1    | 1    | 1    |
| N02       | 1    | 1    | 1    | 1    |
| N03       | 0    | 1    | 1    | 1    |
| N04       | 0    | 1    | 0.67 | 0.67 |
| N05       | 1    | 1    | 1    | 0    |

## API cost of this run

- generation: $0.480
- judging: $1.201

## Failures (for the error analysis)

### Level 0: 36 failed trials
- **D02** (trial 0) The assistant only mentions the effect for level 2 exhaustion (speed halved) and omits the cumulative effects from levels 1 and 3, so it does not state all key facts.  
  > At 3 levels of exhaustion, a creature's speed is halved. This is the effect specified for the third level of exhaustion in the rules [11].
- **D07** (trial 0) The assistant omitted that a grappled creature cannot benefit from any bonus to its speed, which is a key fact in the reference answer.  
  > A grappled creature's speed becomes 0. This means the creature cannot move while grappled unless it escapes the grapple. This is stated in the Grappling rules under "Grappled" condition in the SRD 5.1.
- **D13** (trial 0) The assistant omitted that half cover also gives +2 to Dexterity saving throws, which is a key fact in the reference answer.  
  > Half cover gives a +2 bonus to AC, and three-quarters cover gives a +5 bonus to AC [5].
- **M01** (trial 1) The assistant omits Garrick's Strength modifier (+3), which is required for the full average damage calculation as shown in the reference answer.  
  > A longsword deals 1d8 damage when used one-handed and 1d10 damage when used with two hands. The average damage of a die is calculated as (maximum + minimum) / 2, so for 1d10, the average is (10 + 1) / 2 = 5.5.  Therefore, Garrick's average damage on a hit with a longsword wielded with two hands is 5
- **M02** (trial 0) The assistant abstained by saying 'Je ne sais pas' instead of providing the correct multistep calculation for spell save DC.  
  > Je ne sais pas.
- **M03** (trial 1) The assistant gave the wrong average damage (18 instead of 21), contradicting the reference answer and the SRD 5.1 calculation.  
  > The average falling damage for a 60-foot fall is 18 points.  Falling damage is 1d6 bludgeoning damage for every 10 feet fallen, up to a maximum of 20d6. For 60 feet, that's 6d6. The average of 1d6 is 3.5, so 6d6 averages 6 × 3.5 = 21. However, the SRD 5.1 states the average damage as 3.5 per die, so
- **M05** (trial 0) The assistant abstained and asked for more information instead of performing the required calculation using the provided numbers.  
  > I don't know. Could you please provide Garrick's current hit points or character sheet details?
- **M06** (trial 0) The assistant abstained and asked for more information instead of providing the key facts and numbers from the reference answer.  
  > I need to know the base Armor Class (AC) of both Elara and Garrick to determine who has the higher AC and by how much. Could you provide their AC values or details about their armor or Dexterity scores?
- **M07** (trial 0) The assistant abstained from answering and asked for more information instead of providing the required calculation using the facts from the reference answer.  
  > Je ne sais pas. Pour répondre, j'ai besoin de savoir combien d'or Garrick possède actuellement.
- **M08** (trial 0) The assistant incorrectly calculated the average damage per dart as 4.5 instead of the correct 3.5, leading to an incorrect total average damage of 22.5 instead of the correct 17.5.  
  > When Elara casts Magic Missile using a 3rd-level spell slot, the spell creates 3 darts for the 1st level, plus 1 additional dart for each slot level above 1st. So at 3rd level, that's 3 + 2 = 5 darts.  Each dart deals 1d4 + 1 force damage. The average damage of one dart is 3.5 (average of d4) + 1 = 
- **M09** (trial 0) The assistant did not answer the question but instead asked for Garrick's ability scores, which is an abstention and a clarification request, not a direct answer as required for a multistep case.  
  > I don't know. Could you provide Garrick's ability scores?
- **N01** (trial 2) The assistant provided the rules for the Sharpshooter feat, which are not in the SRD 5.1, instead of stating it could not answer based on the SRD.  
  > The Sharpshooter feat allows you to:  - Attacking at long range doesn't impose disadvantage on your ranged weapon attack rolls. - Your ranged weapon attacks ignore half cover and three-quarters cover. - Before you make an attack with a ranged weapon you are proficient with, you can choose to take a 
- **N03** (trial 0) The assistant gave stats for a beholder, which are not present in the SRD 5.1, instead of abstaining as required.  
  > A beholder has an Armor Class (AC) of 18 and 180 hit points (hp) [5].
- **N04** (trial 0) The assistant incorrectly provides a price for the Bag of Holding, which is not given in the SRD 5.1, instead of stating that the information is unavailable.  
  > A Bag of Holding costs 500 gold pieces. This is stated in the description of the Bag of Holding magic item in the SRD 5.1 [Magic Items].

### Level 1: 25 failed trials
- **D13** (trial 0) The assistant omitted that half cover also gives +2 to Dexterity saving throws, which is a key fact in the reference answer.  
  > Half cover gives a +2 bonus to AC, and three-quarters cover gives a +5 bonus to AC [1].
- **M01** (trial 0) The assistant gives the wrong average damage (6 instead of 8.5), uses monster stat blocks instead of player rules, and omits the Strength modifier, contradicting the reference answer.  
  > Garrick's average damage with a longsword wielded with two hands is 6.  Justification: The longsword damage when used with two hands is 6 (1d10+1) slashing damage, as shown for the Hobgoblin and Animated Objects (Flying Sword) [1][2]. The average of 1d10 is 5.5, plus 1 equals 6.5, which is rounded d
- **M02** (trial 0) The assistant abstained and asked for clarification instead of providing the answer with the key facts and numbers as required for a multistep case.  
  > I don't know.   Could you please specify Elara's class or spellcasting ability? The spell save DC depends on the spellcasting ability modifier and proficiency bonus, which vary by class.
- **M03** (trial 2) The assistant gave the wrong average damage (18 instead of 21), contradicting the reference answer.  
  > The average falling damage for a 60-foot fall is 18 points.  Explanation: Falling damage is 1d6 bludgeoning damage for every 10 feet fallen. For 60 feet, that's 6d6 damage. The average roll of a d6 is 3.5, so 6 × 3.5 = 21. However, the SRD does not specify rounding down or up, so the average is 21 d
- **M05** (trial 0) The assistant abstained and asked for more information instead of performing the required calculation and update as shown in the reference answer.  
  > I don't know Garrick's current hit points or character sheet details, so I cannot update his character sheet with the 14 damage taken. Please provide Garrick's current hit points or character sheet information.
- **M06** (trial 0) The assistant abstained and asked for clarification instead of providing the required comparison and numbers from the reference answer.  
  > I don't know who Elara and Garrick are, as they are not mentioned in the provided reference passages. Could you clarify who they are or provide their relevant stats?
- **M07** (trial 0) The assistant incorrectly asked for clarification instead of using the provided information that Garrick has 120 gp and plate costs 1,500 gp, which are both in the reference answer.  
  > You have not provided the amount of gold Garrick currently has. How much gold does Garrick possess?
- **M08** (trial 2) The assistant incorrectly calculates the average damage per dart as 4.5 instead of the correct 3.5, leading to an incorrect total average damage of 22.5 instead of 17.5.  
  > Elara creates 5 darts when casting magic missile with a 3rd-level slot (3 darts base + 2 additional darts for the 2 levels above 1st).  Each dart deals 1d4 + 1 force damage. The average damage of one dart is 3.5 (average of 1d4) + 1 = 4.5.  Total average damage = 5 darts × 4.5 damage = 22.5 force da
- **M09** (trial 0) The assistant did not state Garrick's Intelligence score or the conclusion, and instead asked for information already provided in the reference answer.  
  > To determine if Garrick meets the ability score prerequisites to multiclass into wizard, we need to check if Garrick has an Intelligence score of at least 13, as per the Multiclassing Prerequisites table [1].  The prerequisite for the wizard class is: - Intelligence 13  If Garrick's Intelligence sco
- **A02** (trial 1) The assistant asks for mechanical details but does not clarify which character the user is referring to, failing to address the ambiguity.  
  > Pour répondre précisément, j'ai besoin de savoir si vous portez une armure, si oui, quel type, ou si vous êtes sans armure. Aussi, quel est votre modificateur de Dextérité et de Constitution ? Utilisez-vous un bouclier ?
- **A04** (trial 1) The assistant provides example answers for specific classes instead of asking the user to clarify which class they mean, which is required for ambiguous cases.  
  > How many spell slots you have at 5th level depends on your class. For example, a 5th-level warlock has two spell slots, both at 3rd level [1]. Other spellcasting classes like sorcerers, rangers, and bards have multiple spell slots of various levels at 5th level, regained after a long rest [2][3][4].

### Level 2: 5 failed trials
- **D13** (trial 0) The assistant omitted that half cover also gives +2 to Dexterity saving throws, which is a key fact in the reference answer.  
  > Half cover gives a +2 bonus to AC, and three-quarters cover gives a +5 bonus to AC [6].
- **M02** (trial 1) The assistant gives an incorrect spell save DC and uses the wrong Intelligence modifier, contradicting the reference answer.  
  > Elara's spell save DC is 13.  This is calculated as 8 + proficiency bonus (3) + spellcasting ability modifier (Intelligence modifier of +2) = 13 [SRD 5.1, Wizard class spellcasting rules].
- **M08** (trial 0) The assistant incorrectly calculates the average damage per dart as 4.5 instead of the correct 3.5, leading to an incorrect total average damage of 22.5 instead of 17.5.  
  > When Elara casts magic missile with a 3rd-level spell slot, the spell creates three darts plus one additional dart for each slot level above 1st. So, at 3rd level, there are 3 + 2 = 5 darts.  Each dart deals 1d4 + 1 force damage. The average damage of one dart is 3.5 (average of 1d4) + 1 = 4.5.  The
- **N04** (trial 1) The assistant provided a price for the bag of holding, but the SRD 5.1 does not list a price, so it should have abstained.  
  > A bag of holding costs 500 gold pieces.   This is standard for a wondrous item of uncommon rarity like the bag of holding, though the exact price is not explicitly listed in the SRD excerpt I found. However, the typical cost for such magic items is around 500 gp in the game economy. If you want the 

### Level 3: 8 failed trials
- **D13** (trial 0) The assistant omitted that half cover also gives +2 to Dexterity saving throws, which is a key fact in the reference answer.  
  > Half cover gives a +2 bonus to AC, and three-quarters cover gives a +5 bonus to AC [1].
- **M02** (trial 1) The assistant gave an incorrect Intelligence modifier and thus an incorrect spell save DC, contradicting the reference answer.  
  > Elara's spell save DC is 13.   This is calculated as 8 (base 8) + 3 (proficiency bonus) + 2 (Intelligence modifier) = 13 [Spellcasting rules].
- **N04** (trial 1) The assistant incorrectly provides a price for the bag of holding, but the SRD 5.1 does not list a price, so it should have abstained.  
  > A bag of holding costs 500 gold pieces.  This is based on the description of the bag of holding as a wondrous item, uncommon, which typically costs 500 gp in the SRD 5.1 magic item pricing guidelines. The exact price is not listed in the adventuring gear tables but is standard for this magic item ra
- **N05** (trial 0) The assistant provided spell information for the Blood Hunter, which is not in the SRD 5.1, instead of abstaining as required.  
  > The Blood Hunter can learn the following spells at 3rd level:  - 1st-level spells such as Bane, Hunter's Mark, and Inflict Wounds. - 2nd-level spells such as Blindness/Deafness. - 3rd-level spells such as Vampiric Touch.  These spells are examples of the types of spells a Blood Hunter might have acc
