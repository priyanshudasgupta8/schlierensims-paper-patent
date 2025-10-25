%THIS IS THE NEW FILE, USE THIS FOR TESTING OR EDITING

% Define grid size
rows = 10;
cols = 10;
grid = zeros(rows, cols);

% Define the range of refractive indices
min_index = 1.0;
max_index = 1.5;

% Assign random refractive indices to each grid cell
refractive_indices = min_index + (max_index - min_index) * rand(rows, cols);

% Plot the grid with refractive indices
figure;
imagesc(refractive_indices);
colorbar;
title('Grid with Refractive Indices');
xlabel('Column');
ylabel('Row');

% Define the light source at the bottom
light_source_position = [rows, round(cols / 2)];
hold on;
plot(light_source_position(2), light_source_position(1), 'ro', 'MarkerSize', 10, 'MarkerFaceColor', 'r');

% Placeholder for light path visualization
light_path = [];

% Function to emit light
function emit_light(source, event)
    % Simulate light propagation (simplified example)
    current_position = light_source_position;
    while current_position(1) > 1
        current_index = refractive_indices(current_position(1), current_position(2));
        next_position = current_position - [1, 0]; % Move up for simplicity
        light_path = [light_path; next_position];
        current_position = next_position;
    end
    plot(light_path(:, 2), light_path(:, 1), 'b-');
end

% Create button to emit light
uicontrol('Style', 'pushbutton', 'String', 'Emit Light', ...
          'Position', [20 20 100 30], ...
          'Callback', @emit_light);
