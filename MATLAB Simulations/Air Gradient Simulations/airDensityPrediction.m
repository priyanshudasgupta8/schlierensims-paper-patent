function analyze_laser_paths
    % Read the laser and circle data from CSV files
    laser_data = readtable('laser_data.csv');
    circle_data = readtable('circle_data.csv');

    % Extract circle positions and radii from the circle_data table
    circle_positions = [circle_data.circle_positions_x, circle_data.circle_positions_y];
    circle_radii = circle_data.circle_radii;

    % Initialize an array to store estimated positions
    estimated_positions = zeros(size(circle_positions));

    % Iterate over each circle to estimate its position
    for i = 1:size(circle_positions, 1)
        actual_position = circle_positions(i, :); % Current circle's actual position
        radius = circle_radii(i); % Current circle's radius
        % Estimate the position of the circle using laser data
        estimated_positions(i, :) = estimate_circle_position(laser_data, actual_position, radius);
    end

    % Convert the estimated positions array to a table
    estimated_positions_table = array2table(estimated_positions, 'VariableNames', {'X', 'Y'});
    % Write the estimated positions to a CSV file
    writetable(estimated_positions_table, 'estimated_circle_positions.csv');

    % Display a message indicating that the estimated positions were saved
    disp('Estimated circle positions saved to estimated_circle_positions.csv');
    
    % Plot the circles based on the estimated positions
    figure; % Create a new figure window
    hold on; % Hold the plot so that multiple circles can be drawn
    theta = linspace(0, 2*pi, 100); % Parameter for drawing circles

    % Iterate over each estimated position to draw the circles
    for i = 1:size(estimated_positions, 1)
        % Calculate the coordinates of the circle's edge
        x_circle = estimated_positions(i, 1) + circle_radii(i) * cos(theta);
        y_circle = estimated_positions(i, 2) + circle_radii(i) * sin(theta);
        % Plot the circle with semi-transparency and a black edge
        fill(x_circle, y_circle, 'r', 'FaceAlpha', 0.3, 'EdgeColor', 'k', 'LineWidth', 0.3);
    end

    hold off; % Release the hold on the plot
    axis equal; % Ensure the axes have equal scaling
    title('Estimated Circle Positions'); % Add a title to the plot
    xlabel('X-axis'); % Label the x-axis
    ylabel('Y-axis'); % Label the y-axis
    grid on; % Add a grid to the plot
end

function estimated_position = estimate_circle_position(laser_data, actual_position, radius)
    % Extract laser start and end positions from the laser_data table
    laser_start_positions = [laser_data.laser_start_x, laser_data.laser_start_y];
    laser_end_positions = [laser_data.laser_end_x, laser_data.laser_end_y];

    % Initialize an array to store intersection points
    intersections = [];

    % Iterate over each laser line
    for i = 1:size(laser_start_positions, 1)
        x1 = laser_start_positions(i, 1); % x-coordinate of the laser's start point
        y1 = laser_start_positions(i, 2); % y-coordinate of the laser's start point
        x2 = laser_end_positions(i, 1); % x-coordinate of the laser's end point
        y2 = laser_end_positions(i, 2); % y-coordinate of the laser's end point

        % Calculate the intersection points between the laser line and the circle
        [intersect_x, intersect_y] = line_circle_intersection(x1, y1, x2, y2, actual_position(1), actual_position(2), radius);

        % If valid intersection points exist, add them to the intersections array
        if ~isempty(intersect_x) && ~isempty(intersect_y)
            intersections = [intersections; intersect_x, intersect_y];
        end
    end

    % If intersection points were found, estimate the circle's position as the mean of these points
    if ~isempty(intersections)
        estimated_position = mean(intersections, 1);
    else
        % If no intersection points, return the actual position
        estimated_position = actual_position;
    end
end

function [intersect_x, intersect_y] = line_circle_intersection(x1, y1, x2, y2, cx, cy, r)
    % Calculate the intersection of a line segment with a circle
    % Line segment from (x1, y1) to (x2, y2)
    % Circle centered at (cx, cy) with radius r

    % Basically calculating the differences between the end points and start points of the line segment
    dx = x2 - x1;
    dy = y2 - y1;

    % Basically calculating the differences between the start point of the line segment and the circle's center
    fx = x1 - cx;
    fy = y1 - cy;

    % Calculate the coefficients of the quadratic equation
    a = dx^2 + dy^2;
    b = 2 * (fx * dx + fy * dy);
    c = (fx^2 + fy^2) - r^2;

    % Calculate the discriminant to determine the nature of the roots
    discriminant = b^2 - 4 * a * c;

    % If the discriminant is negative, there are no real intersections (same way positive means 2 and zero means 1)
    if discriminant < 0
        intersect_x = [];
        intersect_y = [];
        return;
    else
        % Calculate the square root of the discriminant
        discriminant = sqrt(discriminant);
    end

    % Calculate the two possible values of t
    t1 = (-b - discriminant) / (2 * a);
    t2 = (-b + discriminant) / (2 * a);

    % Check for valid intersection points along the line segment
    if t1 >= 0 && t1 <= 1
        intersect_x = x1 + t1 * dx;
        intersect_y = y1 + t1 * dy;
    elseif t2 >= 0 && t2 <= 1
        intersect_x = x1 + t2 * dx;
        intersect_y = y1 + t2 * dy;
    else
        % If no valid intersections, return empty arrays
        intersect_x = [];
        intersect_y = [];
    end
end
