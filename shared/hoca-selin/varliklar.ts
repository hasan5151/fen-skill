// yamalar.py, katmanlar.py ve sesler.py üretir, elle düzenlenmez.
import v0 from './katman/hoca-alkis-bas-kenar.png';
import v1 from './katman/hoca-alkis-bas.png';
import v2 from './katman/hoca-alkis-es.png';
import v3 from './katman/hoca-alkis-govde-kenar.png';
import v4 from './katman/hoca-alkis-govde.png';
import v5 from './katman/hoca-alkis-sag-kenar.png';
import v6 from './katman/hoca-alkis-sag.png';
import v7 from './katman/hoca-alkis-sol-kenar.png';
import v8 from './katman/hoca-alkis-sol.png';
import v9 from './katman/hoca-alkis-tahta.png';
import v10 from './katman/hoca-anlat-es.png';
import v11 from './katman/hoca-anlat-govde-kenar.png';
import v12 from './katman/hoca-anlat-govde.png';
import v13 from './katman/hoca-anlat-onkol-kenar.png';
import v14 from './katman/hoca-anlat-onkol.png';
import v15 from './katman/hoca-anlat-tahta.png';
import v16 from './katman/hoca-dusun-es.png';
import v17 from './katman/hoca-dusun-tahta.png';
import v18 from './katman/hoca-kol-bas-kenar.png';
import v19 from './katman/hoca-kol-bas.png';
import v20 from './katman/hoca-kol-es.png';
import v21 from './katman/hoca-kol-govde-kenar.png';
import v22 from './katman/hoca-kol-govde.png';
import v23 from './katman/hoca-kol-tahta.png';
import v24 from './katman/hoca-parmak-es.png';
import v25 from './katman/hoca-parmak-govde-kenar.png';
import v26 from './katman/hoca-parmak-govde.png';
import v27 from './katman/hoca-parmak-onkol-kenar.png';
import v28 from './katman/hoca-parmak-onkol.png';
import v29 from './katman/hoca-parmak-tahta.png';
import v30 from './katman/hoca-selam-es.png';
import v31 from './katman/hoca-selam-govde-kenar.png';
import v32 from './katman/hoca-selam-govde.png';
import v33 from './katman/hoca-selam-onkol-kenar.png';
import v34 from './katman/hoca-selam-onkol.png';
import v35 from './katman/hoca-selam-tahta.png';
import v36 from './katman/selin-anlat-es.png';
import v37 from './katman/selin-anlat-govde-kenar.png';
import v38 from './katman/selin-anlat-govde.png';
import v39 from './katman/selin-anlat-onkol-kenar.png';
import v40 from './katman/selin-anlat-onkol.png';
import v41 from './katman/selin-anlat-tahta.png';
import v42 from './katman/selin-sok-es.png';
import v43 from './katman/selin-sok-tahta.png';
import v44 from './katman/selin-tamam-es.png';
import v45 from './katman/selin-tamam-govde-kenar.png';
import v46 from './katman/selin-tamam-govde.png';
import v47 from './katman/selin-tamam-onkol-kenar.png';
import v48 from './katman/selin-tamam-onkol.png';
import v49 from './katman/selin-tamam-tahta.png';
import v50 from './poz/hoca-alkis.png';
import v51 from './poz/hoca-anlat.png';
import v52 from './poz/hoca-dusun.png';
import v53 from './poz/hoca-kol.png';
import v54 from './poz/hoca-parmak.png';
import v55 from './poz/hoca-selam.png';
import v56 from './poz/kece.jpg';
import v57 from './poz/selin-anlat.png';
import v58 from './poz/selin-kafa.png';
import v59 from './poz/selin-not.png';
import v60 from './poz/selin-sok.png';
import v61 from './poz/selin-tamam.png';
import v62 from './poz/selin-zipla.png';
import v63 from './ses/alkis1.wav';
import v64 from './ses/alkis2.wav';
import v65 from './ses/alkis3.wav';
import v66 from './ses/parilti.wav';
import v67 from './ses/pit.wav';
import v68 from './yama/hoca-alkis-1.png';
import v69 from './yama/hoca-alkis-2.png';
import v70 from './yama/hoca-alkis-3.png';
import v71 from './yama/hoca-alkis-goz1.png';
import v72 from './yama/hoca-alkis-goz2.png';
import v73 from './yama/hoca-anlat-1.png';
import v74 from './yama/hoca-anlat-2.png';
import v75 from './yama/hoca-anlat-3.png';
import v76 from './yama/hoca-anlat-goz1.png';
import v77 from './yama/hoca-anlat-goz2.png';
import v78 from './yama/hoca-dusun-1.png';
import v79 from './yama/hoca-dusun-2.png';
import v80 from './yama/hoca-dusun-3.png';
import v81 from './yama/hoca-dusun-goz1.png';
import v82 from './yama/hoca-dusun-goz2.png';
import v83 from './yama/hoca-kol-1.png';
import v84 from './yama/hoca-kol-2.png';
import v85 from './yama/hoca-kol-3.png';
import v86 from './yama/hoca-kol-goz1.png';
import v87 from './yama/hoca-kol-goz2.png';
import v88 from './yama/hoca-parmak-1.png';
import v89 from './yama/hoca-parmak-2.png';
import v90 from './yama/hoca-parmak-3.png';
import v91 from './yama/hoca-parmak-goz1.png';
import v92 from './yama/hoca-parmak-goz2.png';
import v93 from './yama/hoca-selam-1.png';
import v94 from './yama/hoca-selam-2.png';
import v95 from './yama/hoca-selam-3.png';
import v96 from './yama/hoca-selam-goz1.png';
import v97 from './yama/hoca-selam-goz2.png';
import v98 from './yama/kafa-el.png';
import v99 from './yama/kafa-taban.png';
import v100 from './yama/not-defter.png';
import v101 from './yama/not-el.png';
import v102 from './yama/not-taban.png';
import v103 from './yama/selin-anlat-0.png';
import v104 from './yama/selin-anlat-1.png';
import v105 from './yama/selin-anlat-2.png';
import v106 from './yama/selin-anlat-goz1.png';
import v107 from './yama/selin-anlat-goz2.png';
import v108 from './yama/selin-kafa-1.png';
import v109 from './yama/selin-kafa-2.png';
import v110 from './yama/selin-kafa-3.png';
import v111 from './yama/selin-kafa-goz1.png';
import v112 from './yama/selin-kafa-goz2.png';
import v113 from './yama/selin-not-1.png';
import v114 from './yama/selin-not-2.png';
import v115 from './yama/selin-not-3.png';
import v116 from './yama/selin-not-goz1.png';
import v117 from './yama/selin-not-goz2.png';
import v118 from './yama/selin-sok-0.png';
import v119 from './yama/selin-sok-1.png';
import v120 from './yama/selin-sok-2.png';
import v121 from './yama/selin-sok-goz1.png';
import v122 from './yama/selin-sok-goz2.png';
import v123 from './yama/selin-tamam-1.png';
import v124 from './yama/selin-tamam-2.png';
import v125 from './yama/selin-tamam-3.png';
import v126 from './yama/selin-tamam-goz1.png';
import v127 from './yama/selin-tamam-goz2.png';
import v128 from './yama/selin-zipla-0.png';
import v129 from './yama/selin-zipla-1.png';
import v130 from './yama/selin-zipla-2.png';
export const V: Record<string, string> = {
  'hoca-alkis-bas-kenar': v0,
  'hoca-alkis-bas': v1,
  'hoca-alkis-es': v2,
  'hoca-alkis-govde-kenar': v3,
  'hoca-alkis-govde': v4,
  'hoca-alkis-sag-kenar': v5,
  'hoca-alkis-sag': v6,
  'hoca-alkis-sol-kenar': v7,
  'hoca-alkis-sol': v8,
  'hoca-alkis-tahta': v9,
  'hoca-anlat-es': v10,
  'hoca-anlat-govde-kenar': v11,
  'hoca-anlat-govde': v12,
  'hoca-anlat-onkol-kenar': v13,
  'hoca-anlat-onkol': v14,
  'hoca-anlat-tahta': v15,
  'hoca-dusun-es': v16,
  'hoca-dusun-tahta': v17,
  'hoca-kol-bas-kenar': v18,
  'hoca-kol-bas': v19,
  'hoca-kol-es': v20,
  'hoca-kol-govde-kenar': v21,
  'hoca-kol-govde': v22,
  'hoca-kol-tahta': v23,
  'hoca-parmak-es': v24,
  'hoca-parmak-govde-kenar': v25,
  'hoca-parmak-govde': v26,
  'hoca-parmak-onkol-kenar': v27,
  'hoca-parmak-onkol': v28,
  'hoca-parmak-tahta': v29,
  'hoca-selam-es': v30,
  'hoca-selam-govde-kenar': v31,
  'hoca-selam-govde': v32,
  'hoca-selam-onkol-kenar': v33,
  'hoca-selam-onkol': v34,
  'hoca-selam-tahta': v35,
  'selin-anlat-es': v36,
  'selin-anlat-govde-kenar': v37,
  'selin-anlat-govde': v38,
  'selin-anlat-onkol-kenar': v39,
  'selin-anlat-onkol': v40,
  'selin-anlat-tahta': v41,
  'selin-sok-es': v42,
  'selin-sok-tahta': v43,
  'selin-tamam-es': v44,
  'selin-tamam-govde-kenar': v45,
  'selin-tamam-govde': v46,
  'selin-tamam-onkol-kenar': v47,
  'selin-tamam-onkol': v48,
  'selin-tamam-tahta': v49,
  'hoca-alkis': v50,
  'hoca-anlat': v51,
  'hoca-dusun': v52,
  'hoca-kol': v53,
  'hoca-parmak': v54,
  'hoca-selam': v55,
  'kece': v56,
  'selin-anlat': v57,
  'selin-kafa': v58,
  'selin-not': v59,
  'selin-sok': v60,
  'selin-tamam': v61,
  'selin-zipla': v62,
  'alkis1': v63,
  'alkis2': v64,
  'alkis3': v65,
  'parilti': v66,
  'pit': v67,
  'hoca-alkis-1': v68,
  'hoca-alkis-2': v69,
  'hoca-alkis-3': v70,
  'hoca-alkis-goz1': v71,
  'hoca-alkis-goz2': v72,
  'hoca-anlat-1': v73,
  'hoca-anlat-2': v74,
  'hoca-anlat-3': v75,
  'hoca-anlat-goz1': v76,
  'hoca-anlat-goz2': v77,
  'hoca-dusun-1': v78,
  'hoca-dusun-2': v79,
  'hoca-dusun-3': v80,
  'hoca-dusun-goz1': v81,
  'hoca-dusun-goz2': v82,
  'hoca-kol-1': v83,
  'hoca-kol-2': v84,
  'hoca-kol-3': v85,
  'hoca-kol-goz1': v86,
  'hoca-kol-goz2': v87,
  'hoca-parmak-1': v88,
  'hoca-parmak-2': v89,
  'hoca-parmak-3': v90,
  'hoca-parmak-goz1': v91,
  'hoca-parmak-goz2': v92,
  'hoca-selam-1': v93,
  'hoca-selam-2': v94,
  'hoca-selam-3': v95,
  'hoca-selam-goz1': v96,
  'hoca-selam-goz2': v97,
  'kafa-el': v98,
  'kafa-taban': v99,
  'not-defter': v100,
  'not-el': v101,
  'not-taban': v102,
  'selin-anlat-0': v103,
  'selin-anlat-1': v104,
  'selin-anlat-2': v105,
  'selin-anlat-goz1': v106,
  'selin-anlat-goz2': v107,
  'selin-kafa-1': v108,
  'selin-kafa-2': v109,
  'selin-kafa-3': v110,
  'selin-kafa-goz1': v111,
  'selin-kafa-goz2': v112,
  'selin-not-1': v113,
  'selin-not-2': v114,
  'selin-not-3': v115,
  'selin-not-goz1': v116,
  'selin-not-goz2': v117,
  'selin-sok-0': v118,
  'selin-sok-1': v119,
  'selin-sok-2': v120,
  'selin-sok-goz1': v121,
  'selin-sok-goz2': v122,
  'selin-tamam-1': v123,
  'selin-tamam-2': v124,
  'selin-tamam-3': v125,
  'selin-tamam-goz1': v126,
  'selin-tamam-goz2': v127,
  'selin-zipla-0': v128,
  'selin-zipla-1': v129,
  'selin-zipla-2': v130,
};
