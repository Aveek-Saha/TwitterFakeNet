// Aggregate scores from research/evaluate_architectures.py
export default {
  "unique": {
    "label": {
      "n": 5962,
      "positive": 820,
      "metrics": {
        "temporal": [
          0.1118,
          0.8904,
          0.0347,
          0.0122
        ],
        "pooled": [
          0.1116,
          0.8905,
          0.0343,
          0.0087
        ],
        "untimed": [
          0.1125,
          0.8891,
          0.0345,
          0.0089
        ],
        "permuted": [
          0.112,
          0.8904,
          0.0343,
          0.0083
        ],
        "pairs": [
          0.1115,
          0.8909,
          0.0342,
          0.0087
        ]
      },
      "comparisons": {
        "pairs_temporal": [
          -0.00035,
          -0.00196,
          0.00105
        ],
        "pairs_pooled": [
          -0.00014,
          -0.00044,
          0.00019
        ],
        "pairs_untimed": [
          -0.001,
          -0.0016,
          -0.00045
        ],
        "pairs_permuted": [
          -0.00047,
          -0.00087,
          -0.00013
        ]
      }
    },
    "expansion": {
      "n": 5868,
      "positive": 847,
      "metrics": {
        "temporal": [
          0.3228,
          0.5329,
          0.0927,
          0.0144
        ],
        "pooled": [
          0.3222,
          0.5345,
          0.0926,
          0.0132
        ],
        "untimed": [
          0.3224,
          0.5339,
          0.0926,
          0.0132
        ],
        "permuted": [
          0.3222,
          0.5345,
          0.0926,
          0.0133
        ],
        "pairs": [
          0.3222,
          0.5345,
          0.0926,
          0.0132
        ],
        "independent": [
          0.3213,
          0.5381,
          0.0924,
          0.017
        ],
        "transition": [
          0.3187,
          0.5446,
          0.0914,
          0.0088
        ],
        "tabular_independent": [
          0.3234,
          0.5325,
          0.0925,
          0.016
        ],
        "tabular_transition": [
          0.3313,
          0.5196,
          0.0941,
          0.0209
        ],
        "temporal_independent": [
          0.321,
          0.5379,
          0.0923,
          0.0118
        ],
        "temporal_transition": [
          0.3239,
          0.5307,
          0.0925,
          0.0066
        ],
        "pooled_transition": [
          0.3186,
          0.5445,
          0.0914,
          0.0087
        ],
        "permuted_transition": [
          0.3187,
          0.5444,
          0.0915,
          0.0087
        ],
        "blank_transition": [
          0.3207,
          0.5381,
          0.092,
          0.0099
        ]
      },
      "comparisons": {
        "pairs_temporal": [
          -0.00059,
          -0.00158,
          0.0004
        ],
        "pairs_pooled": [
          1e-05,
          0.0,
          2e-05
        ],
        "pairs_untimed": [
          -0.00018,
          -0.00031,
          -5e-05
        ],
        "pairs_permuted": [
          1e-05,
          -0.0,
          3e-05
        ],
        "transition_pairs": [
          -0.00354,
          -0.00508,
          -0.00203
        ],
        "transition_independent": [
          -0.0026,
          -0.00425,
          -0.00102
        ],
        "transition_temporal": [
          -0.00414,
          -0.00541,
          -0.00287
        ],
        "transition_temporal_transition": [
          -0.00523,
          -0.00669,
          -0.00389
        ],
        "transition_tabular_transition": [
          -0.01268,
          -0.01613,
          -0.00924
        ],
        "temporal_transition_tabular_transition": [
          -0.00745,
          -0.01062,
          -0.00426
        ],
        "temporal_transition_temporal_independent": [
          0.00291,
          0.00107,
          0.00469
        ],
        "tabular_transition_tabular_independent": [
          0.0079,
          0.00486,
          0.01096
        ],
        "transition_pooled_transition": [
          2e-05,
          -2e-05,
          6e-05
        ],
        "transition_permuted_transition": [
          -1e-05,
          -5e-05,
          3e-05
        ],
        "transition_blank_transition": [
          -0.00202,
          -0.00279,
          -0.00128
        ]
      },
      "horizons": {
        "1": {
          "independent": [
            0.1193,
            0.4935,
            0.0299,
            0.0046
          ],
          "transition": [
            0.1195,
            0.4852,
            0.0302,
            0.0039
          ],
          "tabular_independent": [
            0.1231,
            0.4763,
            0.0306,
            0.0064
          ],
          "tabular_transition": [
            0.1242,
            0.4753,
            0.0309,
            0.0067
          ],
          "temporal_independent": [
            0.1203,
            0.4939,
            0.0298,
            0.0063
          ],
          "temporal_transition": [
            0.1235,
            0.4752,
            0.0308,
            0.008
          ],
          "pooled_transition": [
            0.1195,
            0.4852,
            0.0302,
            0.0038
          ],
          "permuted_transition": [
            0.1196,
            0.4847,
            0.0302,
            0.0038
          ],
          "blank_transition": [
            0.1194,
            0.4887,
            0.03,
            0.0028
          ],
          "positive": 261,
          "difference": [
            0.00023,
            -0.00085,
            0.0013
          ]
        },
        "6": {
          "independent": [
            0.2327,
            0.5151,
            0.0634,
            0.0061
          ],
          "transition": [
            0.2331,
            0.5155,
            0.0634,
            0.0073
          ],
          "tabular_independent": [
            0.2373,
            0.5008,
            0.0642,
            0.0052
          ],
          "tabular_transition": [
            0.2412,
            0.494,
            0.0649,
            0.0123
          ],
          "temporal_independent": [
            0.235,
            0.5098,
            0.0638,
            0.0099
          ],
          "temporal_transition": [
            0.2379,
            0.5004,
            0.0643,
            0.0106
          ],
          "pooled_transition": [
            0.2331,
            0.5156,
            0.0634,
            0.0074
          ],
          "permuted_transition": [
            0.2332,
            0.5154,
            0.0634,
            0.0082
          ],
          "blank_transition": [
            0.2341,
            0.5122,
            0.0636,
            0.008
          ],
          "positive": 566,
          "difference": [
            0.00045,
            -0.00147,
            0.00237
          ]
        },
        "24": {
          "independent": [
            0.3213,
            0.5381,
            0.0924,
            0.017
          ],
          "transition": [
            0.3187,
            0.5446,
            0.0914,
            0.0088
          ],
          "tabular_independent": [
            0.3234,
            0.5325,
            0.0925,
            0.016
          ],
          "tabular_transition": [
            0.3313,
            0.5196,
            0.0941,
            0.0209
          ],
          "temporal_independent": [
            0.321,
            0.5379,
            0.0923,
            0.0118
          ],
          "temporal_transition": [
            0.3239,
            0.5307,
            0.0925,
            0.0066
          ],
          "pooled_transition": [
            0.3186,
            0.5445,
            0.0914,
            0.0087
          ],
          "permuted_transition": [
            0.3187,
            0.5444,
            0.0915,
            0.0087
          ],
          "blank_transition": [
            0.3207,
            0.5381,
            0.092,
            0.0099
          ],
          "positive": 847,
          "difference": [
            -0.0026,
            -0.00425,
            -0.00102
          ]
        }
      }
    }
  },
  "lexical": {
    "label": {
      "n": 3761,
      "positive": 577,
      "metrics": {
        "temporal": [
          0.1479,
          0.823,
          0.0462,
          0.012
        ],
        "pooled": [
          0.1493,
          0.8169,
          0.0469,
          0.0082
        ],
        "untimed": [
          0.1488,
          0.8199,
          0.0467,
          0.0098
        ],
        "permuted": [
          0.1493,
          0.8169,
          0.0469,
          0.0082
        ],
        "pairs": [
          0.1493,
          0.8169,
          0.0469,
          0.0082
        ]
      },
      "comparisons": {
        "pairs_temporal": [
          0.00142,
          -0.00041,
          0.0031
        ],
        "pairs_pooled": [
          -0.0,
          -4e-05,
          5e-05
        ],
        "pairs_untimed": [
          0.00052,
          0.00017,
          0.00089
        ],
        "pairs_permuted": [
          -1e-05,
          -4e-05,
          3e-05
        ]
      }
    },
    "expansion": {
      "n": 3714,
      "positive": 645,
      "metrics": {
        "temporal": [
          0.3536,
          0.5778,
          0.1044,
          0.0232
        ],
        "pooled": [
          0.3557,
          0.5734,
          0.105,
          0.0187
        ],
        "untimed": [
          0.357,
          0.5712,
          0.1054,
          0.0211
        ],
        "permuted": [
          0.3557,
          0.5734,
          0.105,
          0.0187
        ],
        "pairs": [
          0.3557,
          0.5734,
          0.105,
          0.019
        ],
        "independent": [
          0.3561,
          0.5724,
          0.1054,
          0.0262
        ],
        "transition": [
          0.3498,
          0.5843,
          0.1034,
          0.018
        ],
        "tabular_independent": [
          0.3555,
          0.5762,
          0.105,
          0.026
        ],
        "tabular_transition": [
          0.3616,
          0.5697,
          0.1056,
          0.0256
        ],
        "temporal_independent": [
          0.3566,
          0.5746,
          0.1053,
          0.0245
        ],
        "temporal_transition": [
          0.3551,
          0.5757,
          0.1047,
          0.0218
        ],
        "pooled_transition": [
          0.3498,
          0.5843,
          0.1034,
          0.0171
        ],
        "permuted_transition": [
          0.3498,
          0.5843,
          0.1034,
          0.0175
        ],
        "blank_transition": [
          0.3511,
          0.5831,
          0.1037,
          0.0208
        ]
      },
      "comparisons": {
        "pairs_temporal": [
          0.00209,
          0.0008,
          0.00348
        ],
        "pairs_pooled": [
          1e-05,
          -1e-05,
          2e-05
        ],
        "pairs_untimed": [
          -0.00134,
          -0.00183,
          -0.0009
        ],
        "pairs_permuted": [
          1e-05,
          -1e-05,
          2e-05
        ],
        "transition_pairs": [
          -0.00592,
          -0.00951,
          -0.00247
        ],
        "transition_independent": [
          -0.00631,
          -0.00885,
          -0.00388
        ],
        "transition_temporal": [
          -0.00383,
          -0.00693,
          -0.00077
        ],
        "transition_temporal_transition": [
          -0.00527,
          -0.00791,
          -0.00276
        ],
        "transition_tabular_transition": [
          -0.01187,
          -0.01708,
          -0.0067
        ],
        "temporal_transition_tabular_transition": [
          -0.0066,
          -0.01109,
          -0.0021
        ],
        "temporal_transition_temporal_independent": [
          -0.00157,
          -0.00426,
          0.00116
        ],
        "tabular_transition_tabular_independent": [
          0.00616,
          0.00055,
          0.0117
        ],
        "transition_pooled_transition": [
          0.0,
          -3e-05,
          4e-05
        ],
        "transition_permuted_transition": [
          1e-05,
          -4e-05,
          6e-05
        ],
        "transition_blank_transition": [
          -0.00134,
          -0.00206,
          -0.00066
        ]
      },
      "horizons": {
        "1": {
          "independent": [
            0.1347,
            0.4986,
            0.0352,
            0.0107
          ],
          "transition": [
            0.1319,
            0.4962,
            0.035,
            0.0069
          ],
          "tabular_independent": [
            0.1353,
            0.4863,
            0.0355,
            0.0086
          ],
          "tabular_transition": [
            0.1362,
            0.4924,
            0.0354,
            0.0064
          ],
          "temporal_independent": [
            0.1337,
            0.4848,
            0.0354,
            0.0093
          ],
          "temporal_transition": [
            0.1346,
            0.4992,
            0.035,
            0.0089
          ],
          "pooled_transition": [
            0.1319,
            0.4962,
            0.035,
            0.0069
          ],
          "permuted_transition": [
            0.1319,
            0.4964,
            0.035,
            0.0069
          ],
          "blank_transition": [
            0.1319,
            0.4985,
            0.035,
            0.0078
          ],
          "positive": 194,
          "difference": [
            -0.00273,
            -0.00519,
            -0.00056
          ]
        },
        "6": {
          "independent": [
            0.2488,
            0.5602,
            0.0706,
            0.0125
          ],
          "transition": [
            0.2455,
            0.5675,
            0.0696,
            0.015
          ],
          "tabular_independent": [
            0.25,
            0.5556,
            0.0706,
            0.0113
          ],
          "tabular_transition": [
            0.2548,
            0.5535,
            0.0711,
            0.0171
          ],
          "temporal_independent": [
            0.2487,
            0.5617,
            0.0704,
            0.0158
          ],
          "temporal_transition": [
            0.2513,
            0.5595,
            0.0706,
            0.0095
          ],
          "pooled_transition": [
            0.2455,
            0.5675,
            0.0695,
            0.0147
          ],
          "permuted_transition": [
            0.2455,
            0.5674,
            0.0695,
            0.015
          ],
          "blank_transition": [
            0.2461,
            0.5671,
            0.0697,
            0.0127
          ],
          "positive": 422,
          "difference": [
            -0.00328,
            -0.00462,
            -0.00198
          ]
        },
        "24": {
          "independent": [
            0.3561,
            0.5724,
            0.1054,
            0.0262
          ],
          "transition": [
            0.3498,
            0.5843,
            0.1034,
            0.018
          ],
          "tabular_independent": [
            0.3555,
            0.5762,
            0.105,
            0.026
          ],
          "tabular_transition": [
            0.3616,
            0.5697,
            0.1056,
            0.0256
          ],
          "temporal_independent": [
            0.3566,
            0.5746,
            0.1053,
            0.0245
          ],
          "temporal_transition": [
            0.3551,
            0.5757,
            0.1047,
            0.0218
          ],
          "pooled_transition": [
            0.3498,
            0.5843,
            0.1034,
            0.0171
          ],
          "permuted_transition": [
            0.3498,
            0.5843,
            0.1034,
            0.0175
          ],
          "blank_transition": [
            0.3511,
            0.5831,
            0.1037,
            0.0208
          ],
          "positive": 645,
          "difference": [
            -0.00631,
            -0.00885,
            -0.00388
          ]
        }
      }
    }
  },
  "removed": {
    "label": {
      "n": 5792,
      "positive": 820,
      "metrics": {
        "temporal": [
          0.1366,
          0.8614,
          0.0416,
          0.0129
        ],
        "pooled": [
          0.1364,
          0.8539,
          0.0413,
          0.0069
        ],
        "untimed": [
          0.1368,
          0.8544,
          0.0414,
          0.0085
        ],
        "permuted": [
          0.1366,
          0.8541,
          0.0413,
          0.0077
        ],
        "pairs": [
          0.1358,
          0.8553,
          0.0411,
          0.0073
        ]
      },
      "comparisons": {
        "pairs_temporal": [
          -0.00089,
          -0.00256,
          0.00077
        ],
        "pairs_pooled": [
          -0.00065,
          -0.00111,
          -0.00025
        ],
        "pairs_untimed": [
          -0.00104,
          -0.00155,
          -0.00058
        ],
        "pairs_permuted": [
          -0.00085,
          -0.00126,
          -0.00048
        ]
      }
    },
    "expansion": {
      "n": 5693,
      "positive": 998,
      "metrics": {
        "temporal": [
          0.3716,
          0.5426,
          0.1115,
          0.0048
        ],
        "pooled": [
          0.3732,
          0.5391,
          0.112,
          0.0111
        ],
        "untimed": [
          0.3734,
          0.5386,
          0.1121,
          0.011
        ],
        "permuted": [
          0.3732,
          0.5391,
          0.112,
          0.0111
        ],
        "pairs": [
          0.3733,
          0.5391,
          0.1121,
          0.0109
        ],
        "independent": [
          0.3713,
          0.5453,
          0.1112,
          0.0138
        ],
        "transition": [
          0.3682,
          0.5577,
          0.1098,
          0.0173
        ],
        "tabular_independent": [
          0.3708,
          0.5505,
          0.1106,
          0.0149
        ],
        "tabular_transition": [
          0.3764,
          0.5402,
          0.113,
          0.0213
        ],
        "temporal_independent": [
          0.3689,
          0.5524,
          0.1103,
          0.0094
        ],
        "temporal_transition": [
          0.3714,
          0.5463,
          0.111,
          0.0096
        ],
        "pooled_transition": [
          0.3682,
          0.5578,
          0.1098,
          0.0173
        ],
        "permuted_transition": [
          0.3682,
          0.5577,
          0.1098,
          0.0173
        ],
        "blank_transition": [
          0.369,
          0.5558,
          0.11,
          0.0205
        ]
      },
      "comparisons": {
        "pairs_temporal": [
          0.00168,
          0.00052,
          0.00306
        ],
        "pairs_pooled": [
          2e-05,
          1e-05,
          3e-05
        ],
        "pairs_untimed": [
          -0.00011,
          -0.00025,
          2e-05
        ],
        "pairs_permuted": [
          1e-05,
          -0.0,
          2e-05
        ],
        "transition_pairs": [
          -0.00502,
          -0.00905,
          -0.00173
        ],
        "transition_independent": [
          -0.00303,
          -0.00601,
          -0.00012
        ],
        "transition_temporal": [
          -0.00335,
          -0.00632,
          -0.00064
        ],
        "transition_temporal_transition": [
          -0.00315,
          -0.00555,
          -0.00074
        ],
        "transition_tabular_transition": [
          -0.00818,
          -0.01206,
          -0.00423
        ],
        "temporal_transition_tabular_transition": [
          -0.00504,
          -0.00793,
          -0.00216
        ],
        "temporal_transition_temporal_independent": [
          0.00243,
          -0.00015,
          0.00499
        ],
        "tabular_transition_tabular_independent": [
          0.00564,
          0.00096,
          0.0104
        ],
        "transition_pooled_transition": [
          4e-05,
          1e-05,
          7e-05
        ],
        "transition_permuted_transition": [
          -0.0,
          -3e-05,
          3e-05
        ],
        "transition_blank_transition": [
          -0.00074,
          -0.00135,
          -0.00015
        ]
      },
      "horizons": {
        "1": {
          "independent": [
            0.1361,
            0.5016,
            0.0343,
            0.0072
          ],
          "transition": [
            0.1371,
            0.4807,
            0.0352,
            0.0044
          ],
          "tabular_independent": [
            0.1398,
            0.4823,
            0.0355,
            0.0095
          ],
          "tabular_transition": [
            0.145,
            0.4864,
            0.036,
            0.0231
          ],
          "temporal_independent": [
            0.1369,
            0.4971,
            0.0346,
            0.0107
          ],
          "temporal_transition": [
            0.1393,
            0.4852,
            0.0351,
            0.0092
          ],
          "pooled_transition": [
            0.1371,
            0.4809,
            0.0352,
            0.0047
          ],
          "permuted_transition": [
            0.1371,
            0.4808,
            0.0352,
            0.0042
          ],
          "blank_transition": [
            0.1373,
            0.4785,
            0.0353,
            0.0047
          ],
          "positive": 292,
          "difference": [
            0.00102,
            -0.00124,
            0.00326
          ]
        },
        "6": {
          "independent": [
            0.2743,
            0.518,
            0.0771,
            0.0084
          ],
          "transition": [
            0.2754,
            0.5156,
            0.0774,
            0.0119
          ],
          "tabular_independent": [
            0.2799,
            0.509,
            0.0782,
            0.0141
          ],
          "tabular_transition": [
            0.2824,
            0.5018,
            0.0796,
            0.0158
          ],
          "temporal_independent": [
            0.2751,
            0.5162,
            0.0773,
            0.0059
          ],
          "temporal_transition": [
            0.2777,
            0.5079,
            0.078,
            0.0057
          ],
          "pooled_transition": [
            0.2753,
            0.5157,
            0.0774,
            0.0115
          ],
          "permuted_transition": [
            0.2754,
            0.5155,
            0.0774,
            0.0117
          ],
          "blank_transition": [
            0.276,
            0.5126,
            0.0776,
            0.0125
          ],
          "positive": 666,
          "difference": [
            0.00104,
            -0.0009,
            0.00304
          ]
        },
        "24": {
          "independent": [
            0.3713,
            0.5453,
            0.1112,
            0.0138
          ],
          "transition": [
            0.3682,
            0.5577,
            0.1098,
            0.0173
          ],
          "tabular_independent": [
            0.3708,
            0.5505,
            0.1106,
            0.0149
          ],
          "tabular_transition": [
            0.3764,
            0.5402,
            0.113,
            0.0213
          ],
          "temporal_independent": [
            0.3689,
            0.5524,
            0.1103,
            0.0094
          ],
          "temporal_transition": [
            0.3714,
            0.5463,
            0.111,
            0.0096
          ],
          "pooled_transition": [
            0.3682,
            0.5578,
            0.1098,
            0.0173
          ],
          "permuted_transition": [
            0.3682,
            0.5577,
            0.1098,
            0.0173
          ],
          "blank_transition": [
            0.369,
            0.5558,
            0.11,
            0.0205
          ],
          "positive": 998,
          "difference": [
            -0.00303,
            -0.00601,
            -0.00012
          ]
        }
      }
    }
  }
};
