clear;
clc;

% Laser Properties
laser_start = [0, 0]; % Starting at the origin
laser_angle = 0; % Initial angle (horizontal)
laser_length = 10; % Length of the laser before hitting the lens

% Lens properties
lens_position = [5, 0]; % Position of the lens on the x-axis
lens_radius = 1; % Radius of the convex lens
n_lens = 1.5; % Index of refraction for the lens
n_air = 1; % Index of refraction for air
intersection_point = lens_position;


% Generate a random angle deviation for refraction
refraction_angle_deviation = (randi([5, 10])) * pi / 180; % Random angle between 5 and 10 degrees in radians
disp(refraction_angle_deviation);

% Apply Snells Law to calculate the new angle of the laser
incident_angle = laser_angle;
refracted_angle = asin((n_air / n_lens) * sin(incident_angle)) + refraction_angle_deviation;
laser_end_after_refraction = intersection_point + laser_length * [cos(refracted_angle), sin(refracted_angle)];
figure;
hold on;
axis equal;
plot([laser_start(1), lens_position(1)], [laser_start(2), lens_position(2)], 'r-', 'LineWidth', 2); % Initial laser beam
plot([intersection_point(1), laser_end_after_refraction(1)], [intersection_point(2), laser_end_after_refraction(2)], 'b-', 'LineWidth', 2); % Refracted laser beam
rectangle('Position', [lens_position(1)-lens_radius, lens_position(2)-lens_radius, 2*lens_radius, 2*lens_radius], ...
    'Curvature', [1, 1], 'EdgeColor', 'k', 'LineWidth', 1.5); % Lens
plot(intersection_point(1), intersection_point(2), 'ko', 'MarkerFaceColor', 'k'); % Intersection point
xlabel('X-axis');
ylabel('Y-axis');
title('Laser Beam Refraction through a Convex Lens');
legend('Initial Laser Beam', 'Refracted Laser Beam', 'Lens', 'Intersection Point');
grid on;
hold off;
