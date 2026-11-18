"""Pure functional contrasts; no threshold tuning or information-theory claim."""
from itertools import combinations


def effects(values,tokens):
    tokens=tuple(sorted(tokens));assert len(tokens)==4
    empty=values[()];single=[values[(i,)]-empty for i in tokens]
    gain=values[tokens]-empty
    h4=sum((-1)**(4-size)*values[s] for size in range(5) for s in combinations(tokens,size))
    return dict(gain=gain,excess=gain-sum(single),four_way=h4,
        single_gains=single,max_abs_single_gain=max(map(abs,single)),
        max_proper_gain=max(values[s]-empty for size in range(1,4) for s in combinations(tokens,size)),
        mean_gain_by_size={str(size):sum(values[s]-empty for s in combinations(tokens,size))/len(list(combinations(tokens,size))) for size in range(1,5)})


def decoded_flags(scores,tokens):
    tokens=tuple(sorted(tokens));empty=scores[()];joint=scores[tokens]
    single=[scores[(i,)] for i in tokens]
    proper=[scores[s] for size in range(1,4) for s in combinations(tokens,size)]
    return dict(no_single_improves=max(single)<=empty,
        joint_improves=joint>empty,
        decoded_complementarity=max(single)<=empty and joint>max(single) and joint>empty,
        joint_beats_every_proper=joint>empty and joint>max(proper))
