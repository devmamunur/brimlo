import sys, time
from clearvoice import ClearVoice
cv = ClearVoice(task='speech_enhancement', model_names=['MossFormer2_SE_48K'])
t=time.time(); out = cv(input_path=sys.argv[1], online_write=False)
cv.write(out, output_path=sys.argv[2]); print("secs", time.time()-t)
