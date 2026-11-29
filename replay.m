% Regenerate the plotted points of Figure 6 of Chen et al., Sensors 22(19): 7203 (2022),
% https://doi.org/10.3390/s22197203, from MATLAB's default random stream, and compare them with the points read
% off the article PDF (extract_figure_points.py writes the points CSV and axes.csv). Runs in MATLAB and in GNU Octave.
%
%   rng(0);  randn(14400, 1);
%   class1 = mvnrnd([0 0],     [0.1 -0.06; -0.06 0.1], 850);   % = randn(850, 2) * chol(Sigma) + mu
%   class2 = mvnrnd([0.5 0.4], [0.1  0.06;  0.06 0.1], 150);
%
% PDF coordinates are multiples of 0.03 pt (plus a constant), so a coordinate counts as reproduced when
% |published - generated| <= 0.03 pt, converted to axis units with the figure's tick calibration.
% MATLAB: rng(0) = rng('default'); randn is MATLAB's own.  Octave's randn is a different algorithm, so there the
% Mersenne Twister state of rng('default') (mt19937_seed5489_state.txt) is loaded into zig_randn_from_state.m,
% which rebuilds MATLAB's ziggurat transform.

nz = 16400;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

fid = fopen('Sensors-2022-PMC9573695-10.3390--s22197203-process-data-classification-diagram.csv');
C = textscan(fid, '%s %f %f %f %f %f', 'Delimiter', ',', 'HeaderLines', 1);
fclose(fid);
cls = C{1}; pt = C{2}; pubx = C{5}; puby = C{6};
fid = fopen('axes.csv');
A = textscan(fid, '%s %f %f', 'Delimiter', ',', 'HeaderLines', 1);
fclose(fid);
isx = strcmp(A{1}, 'x');
px = polyfit(A{2}(isx), A{3}(isx), 1);   scalex = abs(px(1));
py = polyfit(A{2}(~isx), A{3}(~isx), 1); scaley = abs(py(1));
tolx = 0.03 * scalex; toly = 0.03 * scaley;

% class, mean, covariance, first draw of the first dimension, number of points
names = {'Class 1', 'Class 2'};
mu = {[0 0], [0.5 0.4]};
sigma = {[0.1 -0.06; -0.06 0.1], [0.1 0.06; 0.06 0.1]};
start = [14400 16100];
npts = [850 150];

total = 0; ok = 0;
for c = 1:2
  s = start(c); n = npts(c);
  g = [z(s+1:s+n), z(s+n+1:s+2*n)] * chol(sigma{c}) + repmat(mu{c}, n, 1);
  idx = find(strcmp(cls, names{c}));
  [~, order] = sort(pt(idx)); idx = idx(order);
  okx = abs(pubx(idx) - g(:, 1)) <= tolx;
  oky = abs(puby(idx) - g(:, 2)) <= toly;
  printf('%s: %d of %d coordinates (%d points) reproduced within 0.03 pt\n', names{c}, sum(okx) + sum(oky), 2*n, n);
  total = total + 2*n; ok = ok + sum(okx) + sum(oky);
end
printf('\n%d of %d plotted coordinates reproduced within one PDF coordinate step (0.03 pt)\n', ok, total);
if ok ~= total
  exit(1);
end
