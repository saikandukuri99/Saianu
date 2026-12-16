# Narration lines for the vertical reel (times inside the 'reel' ElevenLabs take).
OUT_JS = 'timeline.js'
START = 0.1
GAP = 0.3
END_HOLD = 2.6
TARGET = None
SPEED = 1.1
GAP_SCALE = 1.0

LINES = [
  dict(id='r1', clip='reel', a=0.08, b=4.0, scene='ego', text="విజయం వస్తే 'ఇదంతా నా ప్రతిభ వల్లే' అనుకుంటాం.", kw={'me': 1.92, 'natural': 3.067}, gap=0.2),
  dict(id='r2', clip='reel', a=4.16, b=10.0, scene='blame',
       subs=[[4.16, "నష్టం వస్తే 'అంతా వాళ్ళ తప్పు' లేదా"], [7.32, "'నా చేతకానితనం' అని నిందించుకుంటాం."]], kw={'them': 5.84, 'bself': 7.6}, gap=0.3),
  dict(id='r3', clip='reel', a=10.08, b=15.0, scene='accept', text='కానీ, మన విజయంలో అదృష్టం పాత్ర కూడా ఉందని అంగీకరిస్తే..',
       kw={'effort': 10.5, 'luck': 12.053, 'accept': 13.707}, gap=0.1),
  dict(id='r4', clip='reel', a=15.04, b=18.28, scene='humble', text='అహంకారం తగ్గుతుంది, వినయం పెరుగుతుంది.', kw={'ego': 15.04, 'grow': 16.64}, gap=0.2),
  dict(id='r5', clip='reel', a=18.32, b=23.88, scene='storm',
       subs=[[18.32, 'వైఫల్యం వెనుక రిస్క్, మన నియంత్రణలో లేని'], [21.547, 'పరిస్థితులు ఉండవచ్చని గ్రహిస్తే..']], kw={'risk': 19.52, 'control': 20.52}, gap=0.1),
  dict(id='r6', clip='reel', a=23.92, b=27.36, scene='calm', text='అనవసరమైన ఆత్మవిమర్శ, నిందలు తగ్గుతాయి.', kw={'self': 24.76, 'less': 26.52}, gap=0.2),
  dict(id='r7', clip='reel', a=27.44, b=30.88, scene='motto', text='అదృష్టాన్ని గుర్తించండి, రిస్క్‌ను గౌరవించండి.', kw={'money': 28.12, 'life': 29.84}, gap=0.3),
  dict(id='r8', clip='reel', a=30.96, b=32.72, scene='comment', text='మీ అభిప్రాయం కామెంట్ చేయండి,', gap=0.05),
  dict(id='r9', clip='reel', a=32.747, b=33.68, scene='follow', text='ఫాలో అవ్వండి!', kw={'sub': 32.747}, gap=0.0),
]
