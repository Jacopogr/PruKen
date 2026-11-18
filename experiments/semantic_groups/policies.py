"""Outcome-blind word-box mapping and question-based quartet policies."""
import random
import numpy as np

SEED = 2026111603
NEW_KINDS = ['question_top', 'question_diverse', 'same_word']


def word_patches(box, width, height):
    if box.get('rotation', 0) != 0:
        return []
    side = max(width, height)
    x = (max(0., box['top_left_x'])*width+(side-width)//2)/side
    y = (max(0., box['top_left_y'])*height+(side-height)//2)/side
    right = (min(1.,box['top_left_x']+box['width'])*width+(side-width)//2)/side
    bottom = (min(1.,box['top_left_y']+box['height'])*height+(side-height)//2)/side
    return [i for i in range(576) if x <= (i%24+.5)/24 <= right and y <= (i//24+.5)/24 <= bottom]


def spread(candidates, count=4):
    chosen = [min(candidates)]
    while len(chosen) < count:
        left = [i for i in candidates if i not in chosen]
        chosen.append(min(left, key=lambda i:(-min((i//24-j//24)**2+(i%24-j%24)**2 for j in chosen),i)))
    return sorted(chosen)


def select_words(info, width, height, question_id):
    eligible = []
    for index, item in enumerate(info):
        patches = word_patches(item['bounding_box'],width,height)
        if len(patches) >= 4 and item['word'].strip():
            eligible.append(dict(kind='same_word',tokens=spread(patches),ocr_index=index,
                ocr_word=item['word'],box=item['bounding_box'],eligible_patches=patches))
    random.Random(f'{SEED}:word:{question_id}').shuffle(eligible)
    selected = []; used = set()
    for group in eligible:
        key = tuple(group['tokens'])
        if key not in used:
            selected.append(group);used.add(key)
        if len(selected)==2: break
    return selected if len(selected)==2 else []


def question_groups(scores, cosine):
    scores=np.asarray(scores);cosine=np.asarray(cosine)
    assert scores.shape==(576,) and np.isfinite(scores).all()
    ranked=np.argsort(-scores,kind='stable').tolist()
    result=[];used=set()
    for repeat in range(2):
        result.append(dict(kind='question_top',repeat=repeat,tokens=sorted(ranked[repeat*4:repeat*4+4])))
        pool=[i for i in ranked[:64] if i not in used]
        chosen=[pool[0]]
        while len(chosen)<4:
            candidates=[i for i in pool if i not in chosen]
            chosen.append(min(candidates,key=lambda i:(max(float(cosine[i,j]) for j in chosen),i)))
        used.update(chosen)
        result.append(dict(kind='question_diverse',repeat=repeat,tokens=sorted(chosen)))
    for g in result:
        g['mean_question_attention']=float(scores[g['tokens']].mean())
    return result
