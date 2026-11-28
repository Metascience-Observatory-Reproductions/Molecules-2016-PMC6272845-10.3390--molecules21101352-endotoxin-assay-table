% Regenerate the "Recovery (%)" values of Table 3 of Wang, Weng, Li & Peng, "A Reliable Method for the
% Evaluation of the Anaphylactoid Reaction Caused by Injectable Drugs", Molecules 21(10): 1352 (2016),
% https://doi.org/10.3390/molecules21101352, from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave.
%
% z = randn(34, 1) after rng('default').  Draws 22-25 (1-based) are printed in rows 1-4 as 100 + 20*z,
% rows 5 and 6 repeat rows 1 and 2, draws 26-34 are printed in rows 7-15.  Same as replay.py
% (stream positions are 0-based there, 1-based here).
%
% MATLAB: rng('default'); randn is MATLAB's own.  Octave's randn is a different algorithm, so there
% the same Mersenne Twister state (mt19937_seed5489_state.txt: 624 words, then a position line) is
% loaded into zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(34, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(34, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

% published "Recovery (%)", rows 1-15 of Table 3
pub = [75.85 114.34 132.60 109.78 75.85 114.34 120.69 114.54 93.93 105.88 84.25 117.77 77.06 78.62 83.81];
% stream position (1-based) of the draw printed in each row
draw = [22 23 24 25 22 23 26 27 28 29 30 31 32 33 34];

gen = 100 + 20 * z(draw);
ok = sum(abs(round(gen' * 100) / 100 - pub) < 1e-9);
printf('max |published - generated| = %.2e\n', max(abs(pub - gen')));
printf('\n%d of %d cells reproduced.\n', ok, numel(pub));
