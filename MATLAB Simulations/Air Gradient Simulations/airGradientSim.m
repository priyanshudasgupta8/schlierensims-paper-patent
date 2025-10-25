function laser_simulation_gui
    % Create the main figure
    f = figure('Position', [100, 100, 600, 600], 'Name', 'Laser Simulation', 'NumberTitle', 'off');
    
    % Slider for number of lasers
    uicontrol('Style', 'text', 'Position', [50, 550, 150, 20], 'String', 'Number of Lasers');
    laser_slider = uicontrol('Style', 'slider', 'Position', [50, 530, 150, 20], 'Min', 1, 'Max', 100, 'Value', 35);
    laser_value = uicontrol('Style', 'text', 'Position', [210, 530, 50, 20], 'String', '35');
    
    % Slider for number of air density circles
    uicontrol('Style', 'text', 'Position', [50, 500, 150, 20], 'String', 'Number of Air Density Circles');
    circle_slider = uicontrol('Style', 'slider', 'Position', [50, 480, 150, 20], 'Min', 1, 'Max', 500, 'Value', 260);
    circle_value = uicontrol('Style', 'text', 'Position', [210, 480, 50, 20], 'String', '260');

    % Slider for minimum circle radius
    uicontrol('Style', 'text', 'Position', [50, 450, 150, 20], 'String', 'Min Circle Radius');
    min_radius_slider = uicontrol('Style', 'slider', 'Position', [50, 430, 150, 20], 'Min', 0.1, 'Max', 10, 'Value', 1);
    min_radius_value = uicontrol('Style', 'text', 'Position', [210, 430, 50, 20], 'String', '1');
    
    % Slider for maximum circle radius
    uicontrol('Style', 'text', 'Position', [50, 400, 150, 20], 'String', 'Max Circle Radius');
    max_radius_slider = uicontrol('Style', 'slider', 'Position', [50, 380, 150, 20], 'Min', 0.1, 'Max', 20, 'Value', 2);
    max_radius_value = uicontrol('Style', 'text', 'Position', [210, 380, 50, 20], 'String', '1');

    % Slider for number of plots
    uicontrol('Style', 'text', 'Position', [50, 350, 150, 20], 'String', 'Number of Plots');
    plot_slider = uicontrol('Style', 'slider', 'Position', [50, 330, 150, 20], 'Min', 1, 'Max', 4, 'Value', 1, 'SliderStep', [1/3, 1/3]);
    plot_value = uicontrol('Style', 'text', 'Position', [210, 330, 50, 20], 'String', '1');

    % Update the displayed value as the slider moves
    addlistener(laser_slider, 'ContinuousValueChange', @(src, event) update_value(src, laser_value));
    addlistener(circle_slider, 'ContinuousValueChange', @(src, event) update_value(src, circle_value));
    addlistener(min_radius_slider, 'ContinuousValueChange', @(src, event) update_value(src, min_radius_value));
    addlistener(max_radius_slider, 'ContinuousValueChange', @(src, event) update_value(src, max_radius_value));
    addlistener(plot_slider, 'ContinuousValueChange', @(src, event) update_value(src, plot_value));
    
    % Run Simulation button
    uicontrol('Style', 'pushbutton', 'Position', [50, 250, 150, 40], 'String', 'Run Simulation', 'Callback', @run_simulation);

    % Nested function to update slider value display
    function update_value(src, display)
        set(display, 'String', num2str(round(get(src, 'Value'))));
    end

    % Nested function to run the simulation
    function run_simulation(~, ~)
        num_lasers = round(get(laser_slider, 'Value'));
        num_circles = round(get(circle_slider, 'Value'));
        min_radius = get(min_radius_slider, 'Value');
        max_radius = get(max_radius_slider, 'Value');
        num_plots = round(get(plot_slider, 'Value'));
        close(f); % Close the GUI
        for p = 1:num_plots
            run_laser_simulation(num_lasers, num_circles, min_radius, max_radius, p); % Call the main simulation function
        end
    end
end

function run_laser_simulation(num_lasers, num_circles, min_radius, max_radius, plot_number)
    n1 = 1; % Refractive index of air

    % Define laser positions
    laser_positions = linspace(-40, 40, num_lasers);

    % Define air density circle parameters
    circle_positions = zeros(num_circles, 2); % Store circle positions
    circle_colors = cell(num_circles, 1); % Store circle colors
    refractive_indices = zeros(num_circles, 1); % Store refractive indices
    circle_radii = min_radius + (max_radius - min_radius) * rand(num_circles, 1); % Random circle radii between min_radius and max_radius

    % Ensure circles don't overlap
    min_distance = 2 * max(circle_radii); % Ensure no overlapping based on maximum radius
    for i = 1:num_circles
        while true
            new_position = [rand * 100 - 50, rand * 100 - 50]; % Random position in a 100x100 grid centered at (0, 0)
            if all(sqrt(sum((circle_positions(1:i-1, :) - new_position).^2, 2)) >= min_distance)
                circle_positions(i, :) = new_position;
                % Randomly assign color and refractive index
                r = rand;
                if r < 1/3
                    circle_colors{i} = [1, 1, 0]; % Yellow
                    refractive_indices(i) = 1.0001 + rand * 0.0002; % 1.0001 to 1.0003
                elseif r < 2/3
                    circle_colors{i} = [1, 0.5, 0]; % Orange
                    refractive_indices(i) = 1.0002 + rand * 0.0002; % 1.0002 to 1.0004
                else
                    circle_colors{i} = [1, 0, 0]; % Red
                    refractive_indices(i) = 1.0003 + rand * 0.0002; % 1.0003 to 1.0005
                end
                break;
            end
        end
    end

    % Define colors for refraction stages
    refraction_colors = {'r', 'b', 'g', 'y', 'c', 'm', 'k'};

    % Plotting
    figure('Name', ['Plot ' num2str(plot_number)], 'NumberTitle', 'off');
    hold on;

    for i = 1:num_lasers
        % Initial laser positions
        x_start = -50; % Start point of laser (coming from the left)
        y_start = laser_positions(i); % Start point of laser (along the lens)
        laser_x = x_start;
        laser_y = y_start;
        
        % Laser direction (initially horizontal)
        laser_dir = [1, 0];
        
        refraction_count = 0; % Count the number of refractions

        % Loop until laser exits the grid or no more interactions
        while laser_x <= 50
            % Find the closest circle that intersects with the laser
            min_dist = Inf;
            closest_circle = 0;
            for j = 1:num_circles
                circle_x = circle_positions(j, 1);
                circle_y = circle_positions(j, 2);
                % Calculate intersection distance if laser intersects with circle
                if abs(laser_y + laser_dir(2) * (circle_x - laser_x) / laser_dir(1) - circle_y) <= circle_radii(j)
                    dist = (circle_x - laser_x) / laser_dir(1);
                    if dist > 0 && dist < min_dist
                        min_dist = dist;
                        closest_circle = j;
                    end
                end
            end
            
            % If an intersection was found, refract the laser
            if closest_circle > 0
                circle_x = circle_positions(closest_circle, 1);
                circle_y = circle_positions(closest_circle, 2);
                
                % Calculate intersection point
                intersection_x = laser_x + min_dist * laser_dir(1);
                intersection_y = laser_y + min_dist * laser_dir(2);
                
                % Plot the segment before refraction
                plot([laser_x, intersection_x], [laser_y, intersection_y], refraction_colors{min(refraction_count + 1, length(refraction_colors))}, 'LineWidth', 2);
                
                % Calculate angle of incidence
                normal_angle = atan2d(intersection_y - circle_y, intersection_x - circle_x);
                incident_angle = atan2d(laser_dir(2), laser_dir(1)) - normal_angle;
                
                % Calculate angle of refraction using Snell's Law
                n2 = refractive_indices(closest_circle);
                refraction_angle = asind((n1 / n2) * sind(incident_angle));
                
                % Update laser direction after refraction
                laser_dir = [cosd(normal_angle + refraction_angle), sind(normal_angle + refraction_angle)];
                
                % Update laser position
                laser_x = intersection_x;
                laser_y = intersection_y;
                
                % Increment refraction count
                refraction_count = refraction_count + 1;
            else
                % For Priyanshu and Tejash, the "50" that is included means that the plot stops at 50 on the x-axis
                plot([laser_x, 50], [laser_y, laser_y + laser_dir(2) * (50 - laser_x) / laser_dir(1)], refraction_colors{min(refraction_count + 1, length(refraction_colors))}, 'LineWidth', 2);
                break;
            end
        end
        
        % Calculate y-value change
        y_change = laser_y - y_start;
        text(x_start - 5, y_start, num2str(y_change, '%.2f'), 'FontSize', 6, 'HorizontalAlignment', 'right');
    end

    % Plot circles
    for j = 1:num_circles
        circle_x = circle_positions(j, 1);
        circle_y = circle_positions(j, 2);
        theta = linspace(0, 2*pi, 100);
        x_circle = circle_radii(j) * cos(theta) + circle_x;
        y_circle = circle_radii(j) * sin(theta) + circle_y;
        fill(x_circle, y_circle, circle_colors{j}, 'FaceAlpha', 0.3, 'EdgeColor', 'k', 'LineWidth', 0.3); % Semi-transparent with black edge
    end

    % Annotate plot
    title(['Multiple Lasers Refraction through Air Density Circles - Plot ' num2str(plot_number)]);
    xlabel('X-axis');
    ylabel('Y-axis');

    axis equal;
    grid on;
    hold off;
end
