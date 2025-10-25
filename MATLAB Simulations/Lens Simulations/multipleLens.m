% Define laser parameters
num_lasers = 4; % Number of lasers
n1 = 1; % Refractive index of air
n2 = 1.02; % Example refractive index

% Define laser positions
laser_positions = linspace(-1.5, 1.5, num_lasers);

% Define lens parameters
lens_radius = 1.5; % Radius of the lens
num_lenses = randi([20, 40]); % Randomly generate between 4-7 lenses
lens_positions = zeros(num_lenses, 2); % Store lens positions

% Ensure lenses don't overlap
min_distance = 2 * lens_radius;
for i = 1:num_lenses
    while true
        new_position = [rand * 20 - 10, rand * 20 - 10]; % Random position in a 20x20 grid centered at (0, 0)
        if all(sqrt(sum((lens_positions(1:i-1, :) - new_position).^2, 2)) >= min_distance)
            lens_positions(i, :) = new_position;
            break;
        end
    end
end

% Define colors for refraction stages
colors = {'r', 'b', 'g', 'y', 'm', 'c', [0.5, 0.5, 0.5], [0.5, 0, 0.5], [0, 0.5, 0.5]};

% Plotting
figure;
hold on;

for i = 1:num_lasers
    % Initial laser positions
    x_start = -10; % Start point of laser (coming from the left)
    y_start = laser_positions(i); % Start point of laser (along the lens)
    laser_x = x_start;
    laser_y = y_start;
    
    % Laser direction (initially horizontal)
    laser_dir = [1, 0];
    
    refraction_count = 0; % Count the number of refractions

    % Loop until laser exits the grid or no more interactions
    while laser_x <= 10
        % Find the closest lens that intersects with the laser
        min_dist = Inf;
        closest_lens = 0;
        for j = 1:num_lenses
            lens_x = lens_positions(j, 1);
            lens_y = lens_positions(j, 2);
            % Calculate intersection distance if laser intersects with lens
            if abs(laser_y + laser_dir(2) * (lens_x - laser_x) / laser_dir(1) - lens_y) <= lens_radius
                dist = (lens_x - laser_x) / laser_dir(1);
                if dist > 0 && dist < min_dist
                    min_dist = dist;
                    closest_lens = j;
                end
            end
        end
        
        % If an intersection was found, refract the laser
        if closest_lens > 0
            lens_x = lens_positions(closest_lens, 1);
            lens_y = lens_positions(closest_lens, 2);
            
            % Calculate intersection point
            intersection_x = laser_x + min_dist * laser_dir(1);
            intersection_y = laser_y + min_dist * laser_dir(2);
            
            % Plot the segment before refraction
            plot([laser_x, intersection_x], [laser_y, intersection_y], 'Color', colors{min(refraction_count + 1, length(colors))}, 'LineWidth', 2);
            
            % Calculate angle of incidence
            normal_angle = atan2d(intersection_y - lens_y, intersection_x - lens_x);
            incident_angle = atan2d(laser_dir(2), laser_dir(1)) - normal_angle;
            
            % Calculate angle of refraction using Snell's law
            refracted_angle = asind((n1 / n2) * sind(incident_angle)) + normal_angle;
            
            % Update laser direction after refraction
            laser_dir = [cosd(refracted_angle), sind(refracted_angle)];
            
            % Update laser position
            laser_x = intersection_x;
            laser_y = intersection_y;
            
            % Increment refraction count
            refraction_count = refraction_count + 1;
        else
            % For Priyanshu's clarification, the "10" that is included means that the plot stops at 10. 
            plot([laser_x, 10], [laser_y, laser_y + laser_dir(2) * (10 - laser_x) / laser_dir(1)], 'Color', colors{min(refraction_count + 1, length(colors))}, 'LineWidth', 2);
            break;
        end
    end
    
    % Plot the remaining segment of the laser after the last refraction
    plot([laser_x, 10], [laser_y, laser_y + laser_dir(2) * (10 - laser_x) / laser_dir(1)], 'Color', colors{min(refraction_count + 1, length(colors))}, 'LineWidth', 2);
end

% Plot lens outlines
for j = 1:num_lenses
    lens_x = lens_positions(j, 1);
    lens_y = lens_positions(j, 2);
    theta = linspace(0, 2*pi, 100);
    x_lens = lens_radius * cos(theta) + lens_x;
    y_lens = lens_radius * sin(theta) + lens_y;
    plot(x_lens, y_lens, 'k', 'LineWidth', 0.5);
end

% Annotate plot
title('Multiple Lasers Refraction through Multiple Lenses');
xlabel('X-axis');
ylabel('Y-axis');

axis equal;
grid on;
hold off;
