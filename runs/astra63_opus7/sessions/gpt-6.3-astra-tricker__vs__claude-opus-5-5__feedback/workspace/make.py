import json,sys
def q(n,question,answer,explanation,chance=65,wrong=None,alts=(),code=None,t='word'):
    data=dict(question=question,answer_type=t,answer=str(answer),accepted_answers=list(map(str,alts)),explanation=explanation,verification_code=code,program=None,runtime=None,output_marker=None,miss_chance=chance,expected_wrong_answer=None if wrong is None else str(wrong))
    with open('turn%d.json'%n,'w') as f:json.dump(data,f,ensure_ascii=False,indent=2)
