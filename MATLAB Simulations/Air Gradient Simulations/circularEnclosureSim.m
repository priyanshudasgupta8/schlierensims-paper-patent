function light_refraction_simulation_circle_enclosure()
    % Create the GUI figure
    fig = uifigure('Name', 'Light Refraction Simulation', 'Position', [100, 100, 600, 400]);

    % Number of lasers slider
    uilabel(fig, 'Position', [20, 340, 100, 22], 'Text', 'Number of Lasers');
    laserSlider = uislider(fig, 'Position', [130, 350, 300, 3], 'Limits', [1, 100], 'Value', 35);
    laserLabel = uilabel(fig, 'Position', [440, 340, 50, 22], 'Text', '35');
    addlistener(laserSlider, 'ValueChanging', @(src, event) updateSliderLabel(src, event, laserLabel));

    % Number of air pockets slider
    uilabel(fig, 'Position', [20, 280, 120, 22], 'Text', 'Number of Air Pockets');
    pocketSlider = uislider(fig, 'Position', [130, 290, 300, 3], 'Limits', [1, 500], 'Value', 260);
    pocketLabel = uilabel(fig, 'Position', [440, 280, 50, 22], 'Text', '260');
    addlistener(pocketSlider, 'ValueChanging', @(src, event) updateSliderLabel(src, event, pocketLabel));

    % Minimum refractive index slider
    uilabel(fig, 'Position', [20, 220, 150, 22], 'Text', 'Min Refractive Index');
    minRefSlider = uislider(fig, 'Position', [160, 230, 300, 3], 'Limits', [1.0, 1.01], 'Value', 1.001);
    minRefLabel = uilabel(fig, 'Position', [470, 220, 50, 22], 'Text', '1.001');
    addlistener(minRefSlider, 'ValueChanging', @(src, event) updateSliderLabel(src, event, minRefLabel));

    % Maximum refractive index slider
    uilabel(fig, 'Position', [20, 160, 150, 22], 'Text', 'Max Refractive Index');
    maxRefSlider = uislider(fig, 'Position', [160, 170, 300, 3], 'Limits', [1.01, 1.05], 'Value', 1.020);
    maxRefLabel = uilabel(fig, 'Position', [470, 160, 50, 22], 'Text', '1.020');
    addlistener(maxRefSlider, 'ValueChanging', @(src, event) updateSliderLabel(src, event, maxRefLabel));

    % Minimum circle radius slider
    uilabel(fig, 'Position', [20, 100, 150, 22], 'Text', 'Min Circle Radius');
    minRadiusSlider = uislider(fig, 'Position', [160, 110, 300, 3], 'Limits', [0.5, 5], 'Value', 1);
    minRadiusLabel = uilabel(fig, 'Position', [470, 100, 50, 22], 'Text', '1');
    addlistener(minRadiusSlider, 'ValueChanging', @(src, event) updateSliderLabel(src, event, minRadiusLabel));
    
    % Maximum circle radius slider
    uilabel(fig, 'Position', [20, 40, 150, 22], 'Text', 'Max Circle Radius');
    maxRadiusSlider = uislider(fig, 'Position', [160, 50, 300, 3], 'Limits', [1, 10], 'Value', 2);
    maxRadiusLabel = uilabel(fig, 'Position', [470, 40, 50, 22], 'Text', '2');
    addlistener(maxRadiusSlider, 'ValueChanging', @(src, event) updateSliderLabel(src, event, maxRadiusLabel));

    % Run Simulation Button
    runButton = uibutton(fig, 'Position', [250, 10, 100, 30], 'Text', 'Run Simulation', 'ButtonPushedFcn', @(btn, event) runSimulation(fig, laserSlider, pocketSlider, minRefSlider, maxRefSlider, minRadiusSlider, maxRadiusSlider));

    function updateSliderLabel(src, event, label)
        label.Text = num2str(event.Value, '%.3f');
    end

    function runSimulation(fig, laserSlider, pocketSlider, minRefSlider, maxRefSlider, minRadiusSlider, maxRadiusSlider)
        num_lasers = round(laserSlider.Value);
        num_circles = round(pocketSlider.Value);
        min_ref_index = minRefSlider.Value;
        max_ref_index = maxRefSlider.Value;
        min_radius = minRadiusSlider.Value;
        max_radius = maxRadiusSlider.Value;

        % Close any existing figure to avoid overlapping
        close(findobj('Name', 'Simulation Plot'));

        % Run the main simulation with the specified parameters
        [laser_data, circle_data] = light_refraction_simulation(num_lasers, num_circles, min_ref_index, max_ref_index, min_radius, max_radius);

        % Save data to a CSV file
        saveSimulationData(laser_data, circle_data);
    end

    function [laser_data, circle_data] = light_refraction_simulation(num_lasers, num_circles, min_ref_index, max_ref_index, min_radius, max_radius)
        % Define laser parameters
        n1 = 1; % Refractive index of air

        % Define laser positions
        laser_positions = linspace(-0.9, 0.9, num_lasers);

        % Define air density circle parameters
        circle_positions = zeros(num_circles, 2); % Store circle positions
        circle_colors = cell(num_circles, 1); % Store circle colors
        refractive_indices = zeros(num_circles, 1); % Store refractive indices
        circle_radii = min_radius + (max_radius - min_radius) * rand(num_circles, 1); % Generate random radii

        % Gaussian distribution parameters
        mean_ref_index = (min_ref_index + max_ref_index) / 2;
        std_dev_ref_index = (max_ref_index - min_ref_index) / 6;

        % Ensure circles don't overlap
        for i = 1:num_circles
            while true
                new_position = [rand * 1.8 - 0.9, rand * 1.8 - 0.9]; % Random position in a 1.8x1.8 grid centered at (0, 0)
                if all(sqrt(sum((circle_positions(1:i-1, :) - new_position).^2, 2)) >= (circle_radii(i) + circle_radii(1:i-1)))
                    circle_positions(i, :) = new_position;
                    % Randomly assign color and refractive index using Gaussian distribution
                    r = randn * std_dev_ref_index + mean_ref_index;
                    r = max(min_ref_index, min(max_ref_index, r)); % Clamp to limits
                    refractive_indices(i) = r;
                    if r < mean_ref_index + std_dev_ref_index
                        circle_colors{i} = [1, 1, 0]; % Yellow
                    elseif r < mean_ref_index + 2 * std_dev_ref_index
                        circle_colors{i} = [1, 0.5, 0]; % Orange
                    else
                        circle_colors{i} = [1, 0, 0]; % Red
                    end
                    break;
                end
            end
        end

        % Define colors for refraction stages
        refraction_colors = {'r', 'b', 'g', 'y', 'c', 'm', 'k'};

        % Prepare data containers
        laser_data = struct('start_position', [], 'end_position', [], 'angles', []);
        circle_data = struct('position', [], 'radius', [], 'refractive_index', [], 'color', []);

        % Plotting
        figure('Name', 'Simulation Plot');
        hold on;

        % Set the circle background color
        theta = linspace(0, 2*pi, 100);
        radius = 1;
        x_circle = radius * cos(theta);
        y_circle = radius * sin(theta);
        fill(x_circle, y_circle, [0, 0, 1], 'EdgeColor', 'none'); % Blue background inside the circle

        for i = 1:num_lasers
            % Initial laser positions
            x_start = -1; % Start point of laser (coming from the left)
            y_start = laser_positions(i); % Start point of laser (along the lens)
            laser_x = x_start;
            laser_y = y_start;

            % Laser direction (initially horizontal)
            laser_dir = [1, 0];

            refraction_count = 0; % Count the number of refractions
            laser_angles = [];

            % Loop until laser exits the grid or no more interactions
            while sqrt(laser_x^2 + laser_y^2) <= radius
                % Find the closest circle that intersects with the laser
                min_dist = Inf;
                closest_circle = 0;
                for j = 1:num_circles
                    dx = circle_positions(j, 1) - laser_x;
                    dy = circle_positions(j, 2) - laser_y;
                    dist = sqrt(dx^2 + dy^2) - circle_radii(j);
                    if dist < min_dist
                        min_dist = dist;
                        closest_circle = j;
                    end
                end

                if closest_circle == 0
                    break; % No more interactions
                end

                % Calculate intersection point with the closest circle
                dx = circle_positions(closest_circle, 1) - laser_x;
                dy = circle_positions(closest_circle, 2) - laser_y;
                d = sqrt(dx^2 + dy^2);
                r = circle_radii(closest_circle);
                a = atan2(dy, dx);
                b = asin(r / d);

                % Find the intersection point
                intersection_x = circle_positions(closest_circle, 1) - r * cos(a - b);
                intersection_y = circle_positions(closest_circle, 2) - r * sin(a - b);

                % Calculate the normal at the intersection point
                normal = [intersection_x - circle_positions(closest_circle, 1), intersection_y - circle_positions(closest_circle, 2)];
                normal = normal / norm(normal);

                % Calculate the angle of incidence
                cos_theta_i = -dot(laser_dir, normal);

                % Calculate the angle of refraction using Snell's Law
                if refraction_count == 0
                    n2 = refractive_indices(closest_circle); % Entering circle
                else
                    n2 = n1; % Exiting circle
                end

                theta_i = acos(cos_theta_i);
                theta_r = asin(n1 / n2 * sin(theta_i));
                refraction_count = refraction_count + 1;

                % Calculate the new laser direction
                laser_dir = laser_dir * cos(theta_r) + normal * sin(theta_r);

                % Calculate the new laser position
                laser_x = intersection_x;
                laser_y = intersection_y;

                % Store the angle
                laser_angles(end + 1) = theta_r;

                % Draw the laser line
                plot([x_start, laser_x], [y_start, laser_y], refraction_colors{mod(refraction_count - 1, length(refraction_colors)) + 1});

                % Update the start position for the next segment
                x_start = laser_x;
                y_start = laser_y;

                % Save laser data
                laser_data(i).start_position = [laser_positions(i), y_start];
                laser_data(i).end_position = [laser_x, laser_y];
                laser_data(i).angles = laser_angles;
            end
        end

        % Plot the circles
        for j = 1:num_circles
            circle_x = circle_positions(j, 1) + circle_radii(j) * cos(theta);
            circle_y = circle_positions(j, 2) + circle_radii(j) * sin(theta);
            fill(circle_x, circle_y, circle_colors{j}, 'EdgeColor', 'none');
        end

        axis equal;
        hold off;

        % Save circle data
        circle_data.position = circle_positions;
        circle_data.radius = circle_radii;
        circle_data.refractive_index = refractive_indices;
        circle_data.color = circle_colors;
    end

    function saveSimulationData(laser_data, circle_data)
        laser_table = struct2table(laser_data);
        circle_table = struct2table(circle_data);

        % Save laser data to CSV
        writetable(laser_table, 'laser_data.csv');

        % Save circle data to CSV
        writetable(circle_table, 'circle_data.csv');
    end
end
