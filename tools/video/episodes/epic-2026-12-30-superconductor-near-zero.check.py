# Epic result of 30 Dec 2026: superconductivity near 0 C in La-Sc-H under pressure (three papers, Nature, 16 Dec 2026).
# A described table, made once on 30 Dec 2026. NO predictions were written first: the numbers were already known to me
# when this was written, so nothing here is a test. It lines the reported temperatures up by two yardsticks.
# Sources of the numbers: the three papers' abstracts as shown on nature.com (onset and zero-resistance temperatures and
# pressures); the 2019 record from Drozdov and others, arXiv 1812.01561 (about 250 K, an onset taken from the warming
# curve / the average of both sweeps; no zero-resistance temperature is printed there); the first preprint of the Jilin
# paper, arXiv 2510.01273 (title claim 298 K, onsets measured on warming only).
C = lambda k: k - 273.15
labs = [  # name, onset K (as printed), zero-resistance K (as printed), pressure range GPa
    ('Song and others (Jilin)',      'above 270', 270, [('cooling', 262), ('warming', 287)], (195, 268)),
    ('Wu and others (Jilin)',        'above 270', 270, [('', 236)],                         (187, 272)),
    ('Du, Guo and others (Max Planck)', '258 to 267', 267, [('', 243)],                      (240, 260)),
]
OLD = 250.0; FREEZER = 255.0; EARTH = 364.0   # GPa at the centre of the Earth (PREM, about 364)
print('lab | resistance starts to fall | reaches zero | margin over the 2019 record of 250 K, by onset')
for n, txt, on, zs, p in labs:
    z = ', '.join('%d K = %+.0f C%s' % (k, C(k), (' (' + w + ')') if w else '') for w, k in zs)
    print('%s | %s K (%+.0f C at the figure used) | %s | %+d K' % (n, txt, C(on), z, on - OLD))
print('Du lower end: 258 K = %+.0f C, margin %+d K' % (C(258), 258 - OLD))
print('old record 250 K = %+.0f C; kitchen freezer -18 C = %.0f K; first preprint 298 K = %+.0f C' % (C(OLD), FREEZER, C(298)))
print('zero-resistance figures: %s C; mean of 262, 243, 236 = %.0f K = %+.0f C' % (', '.join('%+.0f' % C(k) for k in (262, 243, 236)), (262+243+236)/3, C((262+243+236)/3)))
print('Song: cooling 262 K and warming 287 K differ by %d K; halfway is %.1f K = %+.1f C' % (287 - 262, (262+287)/2, C((262+287)/2)))
print('labs whose zero-resistance figure is at or above 273.15 K: cooling 0 of 3; with the warming figure 1 of 3')
print('labs whose onset beats 250 K: 3 of 3')
print('pressure: %d to %d GPa = %.2f to %.2f million atmospheres = %.0f%% to %.0f%% of the centre of the Earth' % (187, 272, 187e9/101325/1e6, 272e9/101325/1e6, 100*187/EARTH, 100*272/EARTH))
