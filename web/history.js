// Aggregate scores from research/evaluate_history.py
export default {
  "unique": {
    "label": {
      "pilot": {
        "n": 5962,
        "positive": 820,
        "metrics": {
          "reference": [
            0.1118,
            0.8904,
            0.0347,
            0.0122
          ],
          "summary": [
            0.0873,
            0.9428,
            0.0262,
            0.0051
          ],
          "separate": [
            0.0912,
            0.9391,
            0.0275,
            0.0055
          ],
          "hypergraph": [
            0.0903,
            0.94,
            0.0272,
            0.0052
          ],
          "recurrent": [
            0.0893,
            0.9401,
            0.0276,
            0.0075
          ],
          "hybrid": [
            0.0897,
            0.9394,
            0.0276,
            0.0054
          ],
          "selected": [
            0.0888,
            0.9411,
            0.027,
            0.0049
          ],
          "empty": [
            0.1004,
            0.9142,
            0.0311,
            0.0047
          ],
          "short": [
            0.0923,
            0.9355,
            0.0281,
            0.0053
          ],
          "at_event": [
            0.0975,
            0.9239,
            0.0303,
            0.0072
          ],
          "shuffle": [
            0.0888,
            0.9418,
            0.027,
            0.0072
          ]
        },
        "comparisons": {
          "selected_reference": [
            -0.02304,
            -0.03125,
            -0.01509
          ],
          "hypergraph_separate": [
            -0.00093,
            -0.00163,
            -0.0003
          ],
          "hybrid_recurrent": [
            0.0004,
            -0.00025,
            0.00106
          ],
          "recurrent_separate": [
            -0.00191,
            -0.00448,
            0.00047
          ],
          "hybrid_hypergraph": [
            -0.00058,
            -0.00306,
            0.00172
          ],
          "selected_summary": [
            0.0015,
            -1e-05,
            0.00305
          ],
          "selected_empty": [
            -0.01162,
            -0.01837,
            -0.00515
          ],
          "selected_short": [
            -0.00346,
            -0.00568,
            -0.00147
          ],
          "selected_at_event": [
            -0.00873,
            -0.01396,
            -0.00351
          ],
          "selected_shuffle": [
            2e-05,
            -0.00142,
            0.00145
          ]
        },
        "choices": [
          "recurrent",
          "summary"
        ]
      },
      "july": {
        "n": 824,
        "positive": 140,
        "metrics": {
          "reference": [
            0.1291,
            0.8793,
            0.0374,
            0.0108
          ],
          "summary": [
            0.1121,
            0.9397,
            0.0339,
            0.017
          ],
          "separate": [
            0.1165,
            0.9345,
            0.0349,
            0.0169
          ],
          "hypergraph": [
            0.12,
            0.9321,
            0.0352,
            0.0172
          ],
          "recurrent": [
            0.1122,
            0.9374,
            0.0332,
            0.0144
          ],
          "hybrid": [
            0.1098,
            0.9384,
            0.0329,
            0.0172
          ],
          "selected": [
            0.1098,
            0.9384,
            0.0329,
            0.0172
          ],
          "empty": [
            0.1125,
            0.9344,
            0.0339,
            0.0139
          ],
          "short": [
            0.1088,
            0.9386,
            0.033,
            0.0118
          ],
          "at_event": [
            0.1181,
            0.9247,
            0.0374,
            0.016
          ],
          "shuffle": [
            0.1103,
            0.939,
            0.033,
            0.0111
          ]
        },
        "comparisons": {
          "selected_reference": [
            -0.0193
          ],
          "hypergraph_separate": [
            0.00347
          ],
          "hybrid_recurrent": [
            -0.00244
          ],
          "recurrent_separate": [
            -0.00431
          ],
          "hybrid_hypergraph": [
            -0.01023
          ],
          "selected_summary": [
            -0.00233
          ],
          "selected_empty": [
            -0.0027
          ],
          "selected_short": [
            0.001
          ],
          "selected_at_event": [
            -0.00832
          ],
          "selected_shuffle": [
            -0.00057
          ]
        },
        "choices": [
          "hybrid"
        ]
      }
    },
    "expansion": {
      "pilot": {
        "n": 5868,
        "positive": 847,
        "metrics": {
          "reference": [
            0.3186,
            0.5445,
            0.0914,
            0.0087
          ],
          "summary": [
            0.3213,
            0.5412,
            0.0919,
            0.0194
          ],
          "separate": [
            0.3213,
            0.5417,
            0.0917,
            0.0192
          ],
          "hypergraph": [
            0.3215,
            0.5412,
            0.0918,
            0.0192
          ],
          "recurrent": [
            0.3185,
            0.5495,
            0.0912,
            0.0189
          ],
          "hybrid": [
            0.3184,
            0.5507,
            0.0912,
            0.02
          ],
          "selected": [
            0.3185,
            0.5495,
            0.0912,
            0.0189
          ],
          "empty": [
            0.3198,
            0.5473,
            0.0916,
            0.0221
          ],
          "short": [
            0.3187,
            0.5485,
            0.0913,
            0.0177
          ],
          "at_event": [
            0.3188,
            0.549,
            0.0912,
            0.0192
          ],
          "shuffle": [
            0.3198,
            0.5449,
            0.0915,
            0.0178
          ]
        },
        "comparisons": {
          "selected_reference": [
            -0.00016,
            -0.00238,
            0.00191
          ],
          "hypergraph_separate": [
            0.00015,
            -0.00017,
            0.00048
          ],
          "hybrid_recurrent": [
            -4e-05,
            -0.00039,
            0.0003
          ],
          "recurrent_separate": [
            -0.00286,
            -0.00432,
            -0.0013
          ],
          "hybrid_hypergraph": [
            -0.00305,
            -0.00437,
            -0.00165
          ],
          "selected_summary": [
            -0.00284,
            -0.00398,
            -0.00162
          ],
          "selected_empty": [
            -0.00129,
            -0.00228,
            -0.00029
          ],
          "selected_short": [
            -0.00025,
            -0.0005,
            -0.0
          ],
          "selected_at_event": [
            -0.00036,
            -0.00103,
            0.00031
          ],
          "selected_shuffle": [
            -0.00138,
            -0.00218,
            -0.00058
          ]
        },
        "choices": [
          "recurrent",
          "recurrent"
        ],
        "reference_horizons": [
          [
            0.1195,
            0.4852,
            0.0302,
            0.0038
          ],
          [
            0.2331,
            0.5156,
            0.0634,
            0.0074
          ],
          [
            0.3186,
            0.5445,
            0.0914,
            0.0087
          ]
        ],
        "selected_horizons": [
          [
            0.12,
            0.4831,
            0.0302,
            0.0063
          ],
          [
            0.2333,
            0.5155,
            0.0637,
            0.0131
          ],
          [
            0.3185,
            0.5495,
            0.0912,
            0.0189
          ]
        ]
      },
      "july": {
        "n": 814,
        "positive": 127,
        "metrics": {
          "reference": [
            0.3034,
            0.6426,
            0.0849,
            0.0227
          ],
          "summary": [
            0.2994,
            0.6523,
            0.0833,
            0.0201
          ],
          "separate": [
            0.3017,
            0.6491,
            0.084,
            0.0204
          ],
          "hypergraph": [
            0.3005,
            0.6507,
            0.0838,
            0.0188
          ],
          "recurrent": [
            0.2994,
            0.6519,
            0.0835,
            0.0176
          ],
          "hybrid": [
            0.2995,
            0.6513,
            0.0836,
            0.0185
          ],
          "selected": [
            0.2994,
            0.6519,
            0.0835,
            0.0176
          ],
          "empty": [
            0.2999,
            0.65,
            0.0838,
            0.014
          ],
          "short": [
            0.2992,
            0.6516,
            0.0833,
            0.0185
          ],
          "at_event": [
            0.301,
            0.6452,
            0.0842,
            0.0212
          ],
          "shuffle": [
            0.301,
            0.6474,
            0.0843,
            0.0149
          ]
        },
        "comparisons": {
          "selected_reference": [
            -0.00404
          ],
          "hypergraph_separate": [
            -0.00113
          ],
          "hybrid_recurrent": [
            7e-05
          ],
          "recurrent_separate": [
            -0.00227
          ],
          "hybrid_hypergraph": [
            -0.00107
          ],
          "selected_summary": [
            -4e-05
          ],
          "selected_empty": [
            -0.0005
          ],
          "selected_short": [
            0.00022
          ],
          "selected_at_event": [
            -0.00166
          ],
          "selected_shuffle": [
            -0.00164
          ]
        },
        "choices": [
          "recurrent"
        ],
        "reference_horizons": [
          [
            0.1031,
            0.6498,
            0.0284,
            0.0125
          ],
          [
            0.2146,
            0.643,
            0.0559,
            0.0114
          ],
          [
            0.3034,
            0.6426,
            0.0849,
            0.0227
          ]
        ],
        "selected_horizons": [
          [
            0.1025,
            0.6616,
            0.0282,
            0.0101
          ],
          [
            0.2088,
            0.6611,
            0.0536,
            0.0157
          ],
          [
            0.2994,
            0.6519,
            0.0835,
            0.0176
          ]
        ]
      }
    }
  },
  "lexical": {
    "label": {
      "pilot": {
        "n": 3761,
        "positive": 577,
        "metrics": {
          "reference": [
            0.1479,
            0.823,
            0.0462,
            0.012
          ],
          "summary": [
            0.1213,
            0.9066,
            0.0367,
            0.006
          ],
          "separate": [
            0.1211,
            0.911,
            0.0362,
            0.0077
          ],
          "hypergraph": [
            0.1207,
            0.9108,
            0.0362,
            0.0068
          ],
          "recurrent": [
            0.1185,
            0.9115,
            0.0364,
            0.0061
          ],
          "hybrid": [
            0.1184,
            0.9119,
            0.0364,
            0.0062
          ],
          "selected": [
            0.1192,
            0.9101,
            0.0366,
            0.0068
          ],
          "empty": [
            0.1284,
            0.8885,
            0.0392,
            0.0073
          ],
          "short": [
            0.1207,
            0.9078,
            0.0369,
            0.0067
          ],
          "at_event": [
            0.1256,
            0.8929,
            0.0387,
            0.0086
          ],
          "shuffle": [
            0.1163,
            0.9169,
            0.0356,
            0.0086
          ]
        },
        "comparisons": {
          "selected_reference": [
            -0.02868,
            -0.03842,
            -0.01934
          ],
          "hypergraph_separate": [
            -0.00038,
            -0.00142,
            0.00057
          ],
          "hybrid_recurrent": [
            -8e-05,
            -0.00128,
            0.00127
          ],
          "recurrent_separate": [
            -0.00257,
            -0.00765,
            0.00224
          ],
          "hybrid_hypergraph": [
            -0.00227,
            -0.00666,
            0.00187
          ],
          "selected_summary": [
            -0.00201,
            -0.00666,
            0.00238
          ],
          "selected_empty": [
            -0.00914,
            -0.01439,
            -0.00365
          ],
          "selected_short": [
            -0.00143,
            -0.00297,
            -1e-05
          ],
          "selected_at_event": [
            -0.00634,
            -0.0119,
            -0.00115
          ],
          "selected_shuffle": [
            0.00295,
            -5e-05,
            0.0061
          ]
        },
        "choices": [
          "hybrid",
          "recurrent"
        ]
      },
      "july": {
        "n": 565,
        "positive": 112,
        "metrics": {
          "reference": [
            0.1602,
            0.8849,
            0.0478,
            0.0247
          ],
          "summary": [
            0.1433,
            0.9244,
            0.0442,
            0.0248
          ],
          "separate": [
            0.1473,
            0.9205,
            0.0469,
            0.0229
          ],
          "hypergraph": [
            0.1465,
            0.9204,
            0.0467,
            0.0253
          ],
          "recurrent": [
            0.1442,
            0.9241,
            0.0451,
            0.0195
          ],
          "hybrid": [
            0.1429,
            0.9272,
            0.0452,
            0.0215
          ],
          "selected": [
            0.1429,
            0.9272,
            0.0452,
            0.0215
          ],
          "empty": [
            0.1491,
            0.9052,
            0.0461,
            0.0185
          ],
          "short": [
            0.1391,
            0.9297,
            0.0437,
            0.0173
          ],
          "at_event": [
            0.1479,
            0.9046,
            0.0466,
            0.0226
          ],
          "shuffle": [
            0.1476,
            0.9233,
            0.0457,
            0.019
          ]
        },
        "comparisons": {
          "selected_reference": [
            -0.01728
          ],
          "hypergraph_separate": [
            -0.0008
          ],
          "hybrid_recurrent": [
            -0.00132
          ],
          "recurrent_separate": [
            -0.00303
          ],
          "hybrid_hypergraph": [
            -0.00355
          ],
          "selected_summary": [
            -0.00035
          ],
          "selected_empty": [
            -0.00619
          ],
          "selected_short": [
            0.0038
          ],
          "selected_at_event": [
            -0.00497
          ],
          "selected_shuffle": [
            -0.00468
          ]
        },
        "choices": [
          "hybrid"
        ]
      }
    },
    "expansion": {
      "pilot": {
        "n": 3714,
        "positive": 645,
        "metrics": {
          "reference": [
            0.3498,
            0.5843,
            0.1034,
            0.0171
          ],
          "summary": [
            0.3527,
            0.5793,
            0.1038,
            0.0217
          ],
          "separate": [
            0.3534,
            0.5784,
            0.1039,
            0.02
          ],
          "hypergraph": [
            0.3534,
            0.5781,
            0.104,
            0.0199
          ],
          "recurrent": [
            0.351,
            0.5859,
            0.1035,
            0.0235
          ],
          "hybrid": [
            0.3508,
            0.5868,
            0.1035,
            0.0238
          ],
          "selected": [
            0.3533,
            0.5792,
            0.1039,
            0.0234
          ],
          "empty": [
            0.3531,
            0.5803,
            0.104,
            0.0256
          ],
          "short": [
            0.3523,
            0.5827,
            0.1039,
            0.0234
          ],
          "at_event": [
            0.3526,
            0.5803,
            0.1038,
            0.0257
          ],
          "shuffle": [
            0.3538,
            0.5774,
            0.1042,
            0.0211
          ]
        },
        "comparisons": {
          "selected_reference": [
            0.00352,
            0.00018,
            0.00656
          ],
          "hypergraph_separate": [
            1e-05,
            -0.0005,
            0.00052
          ],
          "hybrid_recurrent": [
            -0.00017,
            -0.00091,
            0.0005
          ],
          "recurrent_separate": [
            -0.00239,
            -0.00462,
            -0.00042
          ],
          "hybrid_hypergraph": [
            -0.00257,
            -0.00478,
            -0.00049
          ],
          "selected_summary": [
            0.00062,
            -0.00057,
            0.00188
          ],
          "selected_empty": [
            0.00018,
            -0.00129,
            0.00156
          ],
          "selected_short": [
            0.00099,
            -0.00027,
            0.00246
          ],
          "selected_at_event": [
            0.0007,
            -4e-05,
            0.00144
          ],
          "selected_shuffle": [
            -0.00049,
            -0.00169,
            0.00077
          ]
        },
        "choices": [
          "recurrent",
          "summary"
        ],
        "reference_horizons": [
          [
            0.1319,
            0.4962,
            0.035,
            0.0069
          ],
          [
            0.2455,
            0.5675,
            0.0695,
            0.0147
          ],
          [
            0.3498,
            0.5843,
            0.1034,
            0.0171
          ]
        ],
        "selected_horizons": [
          [
            0.1323,
            0.4906,
            0.0352,
            0.0074
          ],
          [
            0.2468,
            0.5667,
            0.0697,
            0.0117
          ],
          [
            0.3533,
            0.5792,
            0.1039,
            0.0234
          ]
        ]
      },
      "july": {
        "n": 557,
        "positive": 105,
        "metrics": {
          "reference": [
            0.3326,
            0.6772,
            0.0975,
            0.0337
          ],
          "summary": [
            0.3402,
            0.6535,
            0.099,
            0.0308
          ],
          "separate": [
            0.3371,
            0.6594,
            0.0983,
            0.0216
          ],
          "hypergraph": [
            0.3333,
            0.6673,
            0.0974,
            0.0313
          ],
          "recurrent": [
            0.3379,
            0.6583,
            0.0992,
            0.0188
          ],
          "hybrid": [
            0.3384,
            0.6566,
            0.0993,
            0.0183
          ],
          "selected": [
            0.3379,
            0.6583,
            0.0992,
            0.0188
          ],
          "empty": [
            0.3393,
            0.6515,
            0.0991,
            0.0279
          ],
          "short": [
            0.3381,
            0.655,
            0.0992,
            0.0195
          ],
          "at_event": [
            0.339,
            0.6536,
            0.0993,
            0.0152
          ],
          "shuffle": [
            0.3406,
            0.6522,
            0.0994,
            0.0273
          ]
        },
        "comparisons": {
          "selected_reference": [
            0.00531
          ],
          "hypergraph_separate": [
            -0.00384
          ],
          "hybrid_recurrent": [
            0.00052
          ],
          "recurrent_separate": [
            0.00078
          ],
          "hybrid_hypergraph": [
            0.00514
          ],
          "selected_summary": [
            -0.00233
          ],
          "selected_empty": [
            -0.00145
          ],
          "selected_short": [
            -0.00016
          ],
          "selected_at_event": [
            -0.00109
          ],
          "selected_shuffle": [
            -0.00266
          ]
        },
        "choices": [
          "recurrent"
        ],
        "reference_horizons": [
          [
            0.126,
            0.6621,
            0.0354,
            0.025
          ],
          [
            0.2438,
            0.6531,
            0.0676,
            0.0165
          ],
          [
            0.3326,
            0.6772,
            0.0975,
            0.0337
          ]
        ],
        "selected_horizons": [
          [
            0.1324,
            0.6586,
            0.0376,
            0.0279
          ],
          [
            0.2485,
            0.6392,
            0.0694,
            0.02
          ],
          [
            0.3379,
            0.6583,
            0.0992,
            0.0188
          ]
        ]
      }
    }
  },
  "removed": {
    "label": {
      "pilot": {
        "n": 5792,
        "positive": 820,
        "metrics": {
          "reference": [
            0.1366,
            0.8614,
            0.0416,
            0.0129
          ],
          "summary": [
            0.1043,
            0.9304,
            0.0302,
            0.0052
          ],
          "separate": [
            0.1054,
            0.9283,
            0.031,
            0.0066
          ],
          "hypergraph": [
            0.106,
            0.9268,
            0.0313,
            0.0071
          ],
          "recurrent": [
            0.1064,
            0.9247,
            0.032,
            0.0043
          ],
          "hybrid": [
            0.1072,
            0.924,
            0.0322,
            0.0045
          ],
          "selected": [
            0.1064,
            0.9247,
            0.032,
            0.0043
          ],
          "empty": [
            0.1273,
            0.883,
            0.0381,
            0.0074
          ],
          "short": [
            0.1098,
            0.9191,
            0.0331,
            0.0058
          ],
          "at_event": [
            0.1183,
            0.9061,
            0.036,
            0.012
          ],
          "shuffle": [
            0.1054,
            0.9248,
            0.032,
            0.0043
          ]
        },
        "comparisons": {
          "selected_reference": [
            -0.03022,
            -0.04055,
            -0.02109
          ],
          "hypergraph_separate": [
            0.00057,
            -0.00048,
            0.00148
          ],
          "hybrid_recurrent": [
            0.00075,
            9e-05,
            0.00141
          ],
          "recurrent_separate": [
            0.00101,
            -0.0024,
            0.00442
          ],
          "hybrid_hypergraph": [
            0.00119,
            -0.00194,
            0.00434
          ],
          "selected_summary": [
            0.00209,
            -0.00304,
            0.00725
          ],
          "selected_empty": [
            -0.02092,
            -0.02898,
            -0.01298
          ],
          "selected_short": [
            -0.00335,
            -0.00498,
            -0.00174
          ],
          "selected_at_event": [
            -0.01188,
            -0.01731,
            -0.00614
          ],
          "selected_shuffle": [
            0.00098,
            -0.00145,
            0.00322
          ]
        },
        "choices": [
          "recurrent",
          "recurrent"
        ]
      },
      "july": {
        "n": 778,
        "positive": 138,
        "metrics": {
          "reference": [
            0.1482,
            0.886,
            0.0436,
            0.0166
          ],
          "summary": [
            0.1329,
            0.9238,
            0.0392,
            0.0201
          ],
          "separate": [
            0.1396,
            0.9135,
            0.0404,
            0.0272
          ],
          "hypergraph": [
            0.147,
            0.9122,
            0.0407,
            0.0288
          ],
          "recurrent": [
            0.1303,
            0.9219,
            0.0377,
            0.0141
          ],
          "hybrid": [
            0.1289,
            0.9241,
            0.0373,
            0.0121
          ],
          "selected": [
            0.1396,
            0.9135,
            0.0404,
            0.0272
          ],
          "empty": [
            0.1393,
            0.9173,
            0.0411,
            0.0249
          ],
          "short": [
            0.1364,
            0.9109,
            0.0406,
            0.0187
          ],
          "at_event": [
            0.1576,
            0.8958,
            0.0458,
            0.0217
          ],
          "shuffle": [
            0.1396,
            0.9135,
            0.0404,
            0.0272
          ]
        },
        "comparisons": {
          "selected_reference": [
            -0.00866
          ],
          "hypergraph_separate": [
            0.00741
          ],
          "hybrid_recurrent": [
            -0.00133
          ],
          "recurrent_separate": [
            -0.0093
          ],
          "hybrid_hypergraph": [
            -0.01804
          ],
          "selected_summary": [
            0.00668
          ],
          "selected_empty": [
            0.00022
          ],
          "selected_short": [
            0.00315
          ],
          "selected_at_event": [
            -0.01803
          ],
          "selected_shuffle": [
            -0.0
          ]
        },
        "choices": [
          "separate"
        ]
      }
    },
    "expansion": {
      "pilot": {
        "n": 5693,
        "positive": 998,
        "metrics": {
          "reference": [
            0.3682,
            0.5578,
            0.1098,
            0.0173
          ],
          "summary": [
            0.3684,
            0.5608,
            0.1097,
            0.0225
          ],
          "separate": [
            0.3677,
            0.562,
            0.1095,
            0.0256
          ],
          "hypergraph": [
            0.3676,
            0.5619,
            0.1095,
            0.0245
          ],
          "recurrent": [
            0.3675,
            0.5617,
            0.1094,
            0.0221
          ],
          "hybrid": [
            0.3675,
            0.5621,
            0.1094,
            0.0217
          ],
          "selected": [
            0.3675,
            0.5621,
            0.1094,
            0.0217
          ],
          "empty": [
            0.3691,
            0.5585,
            0.1098,
            0.0233
          ],
          "short": [
            0.3677,
            0.5615,
            0.1094,
            0.023
          ],
          "at_event": [
            0.3684,
            0.5599,
            0.1096,
            0.0239
          ],
          "shuffle": [
            0.369,
            0.5576,
            0.1099,
            0.0224
          ]
        },
        "comparisons": {
          "selected_reference": [
            -0.0007,
            -0.00444,
            0.00278
          ],
          "hypergraph_separate": [
            -8e-05,
            -0.00045,
            0.00028
          ],
          "hybrid_recurrent": [
            -5e-05,
            -0.00034,
            0.00027
          ],
          "recurrent_separate": [
            -0.00018,
            -0.00213,
            0.00165
          ],
          "hybrid_hypergraph": [
            -0.00015,
            -0.00222,
            0.00175
          ],
          "selected_summary": [
            -0.00096,
            -0.00263,
            0.00073
          ],
          "selected_empty": [
            -0.00166,
            -0.00276,
            -0.00071
          ],
          "selected_short": [
            -0.00023,
            -0.00059,
            0.00011
          ],
          "selected_at_event": [
            -0.00095,
            -0.00187,
            -6e-05
          ],
          "selected_shuffle": [
            -0.00155,
            -0.00242,
            -0.00071
          ]
        },
        "choices": [
          "hybrid",
          "hybrid"
        ],
        "reference_horizons": [
          [
            0.1371,
            0.4809,
            0.0352,
            0.0047
          ],
          [
            0.2753,
            0.5157,
            0.0774,
            0.0115
          ],
          [
            0.3682,
            0.5578,
            0.1098,
            0.0173
          ]
        ],
        "selected_horizons": [
          [
            0.1359,
            0.4985,
            0.0345,
            0.0029
          ],
          [
            0.2737,
            0.5238,
            0.0767,
            0.014
          ],
          [
            0.3675,
            0.5621,
            0.1094,
            0.0217
          ]
        ]
      },
      "july": {
        "n": 767,
        "positive": 151,
        "metrics": {
          "reference": [
            0.3634,
            0.6394,
            0.1094,
            0.0325
          ],
          "summary": [
            0.3619,
            0.6417,
            0.1085,
            0.0252
          ],
          "separate": [
            0.3573,
            0.6498,
            0.107,
            0.0257
          ],
          "hypergraph": [
            0.357,
            0.6505,
            0.107,
            0.0307
          ],
          "recurrent": [
            0.3587,
            0.6479,
            0.1076,
            0.0259
          ],
          "hybrid": [
            0.3589,
            0.6472,
            0.1078,
            0.0252
          ],
          "selected": [
            0.3573,
            0.6498,
            0.107,
            0.0257
          ],
          "empty": [
            0.3587,
            0.6483,
            0.1076,
            0.0235
          ],
          "short": [
            0.3579,
            0.6501,
            0.107,
            0.0302
          ],
          "at_event": [
            0.3584,
            0.6462,
            0.1076,
            0.0206
          ],
          "shuffle": [
            0.3573,
            0.6498,
            0.107,
            0.0257
          ]
        },
        "comparisons": {
          "selected_reference": [
            -0.00606
          ],
          "hypergraph_separate": [
            -0.0003
          ],
          "hybrid_recurrent": [
            0.00015
          ],
          "recurrent_separate": [
            0.00138
          ],
          "hybrid_hypergraph": [
            0.00182
          ],
          "selected_summary": [
            -0.00456
          ],
          "selected_empty": [
            -0.00131
          ],
          "selected_short": [
            -0.00058
          ],
          "selected_at_event": [
            -0.00104
          ],
          "selected_shuffle": [
            -0.0
          ]
        },
        "choices": [
          "separate"
        ],
        "reference_horizons": [
          [
            0.1382,
            0.5871,
            0.0368,
            0.0142
          ],
          [
            0.264,
            0.6097,
            0.0735,
            0.0254
          ],
          [
            0.3634,
            0.6394,
            0.1094,
            0.0325
          ]
        ],
        "selected_horizons": [
          [
            0.1388,
            0.5827,
            0.0368,
            0.0086
          ],
          [
            0.2608,
            0.6215,
            0.0719,
            0.0288
          ],
          [
            0.3573,
            0.6498,
            0.107,
            0.0257
          ]
        ]
      }
    }
  }
};
