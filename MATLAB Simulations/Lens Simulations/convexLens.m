function enhanced_optics_simulation
    % Initial lens properties
    focal_length = 100; % initial focal length in cm
    lens_vertical_radius = 10; % in cm
    lens_horizontal_radius = 5; % in cm
    num_rays = 10;
    ray_spacing = 2; % in cm
    lens_vertical_position = 0; % initial vertical position of the lens
    initial_lens_angle = 0; % initial angle of the lens in degrees

    % Create a UI figure window
    f = uifigure('Name', 'Enhanced Optics Simulation', 'NumberTitle', 'off', 'Position', [100, 100, 800, 800]);

    % Create a slider for focal length
    focal_slider = uislider(f, ...
        'Position', [100, 50, 500, 3], ...
        'Limits', [50, 200], ...
        'Value', focal_length, ...
        'MajorTicks', 50:25:200, ...
        'ValueChangedFcn', @update_plot);

    % Create a slider for horizontal lens position
    position_slider = uislider(f, ...
        'Position', [100, 100, 500, 3], ...
        'Limits', [-100, 100], ...
        'Value', 0, ...
        'MajorTicks', -100:25:100, ...
        'ValueChangedFcn', @update_plot);

    % Create a slider for vertical lens position
    vertical_position_slider = uislider(f, ...
        'Position', [100, 150, 500, 3], ...
        'Limits', [-50, 50], ...
        'Value', 0, ...
        'MajorTicks', -50:10:50, ...
        'ValueChangedFcn', @update_plot);

    % Create a slider for lens angle
    lens_angle_slider = uislider(f, ...
        'Position', [100, 200, 500, 3], ...
        'Limits', [-45, 45], ...
        'Value', initial_lens_angle, ...
        'MajorTicks', -45:15:45, ...
        'ValueChangedFcn', @update_plot);

    % Create a label to display the focal length
    focal_length_text = uilabel(f, ...
        'Position', [610, 40, 150, 22], ...
        'Text', ['Focal Length: ' num2str(focal_length) ' cm']);

    % Create a label to display the horizontal lens position
    position_text = uilabel(f, ...
        'Position', [610, 90, 150, 22], ...
        'Text', ['Lens Position: ' num2str(0) ' cm']);

    % Create a label to display the vertical lens position
    vertical_position_text = uilabel(f, ...
        'Position', [610, 140, 150, 22], ...
        'Text', ['Vertical Position: ' num2str(0) ' cm']);

    % Create a label to display the lens angle
    lens_angle_text = uilabel(f, ...
        'Position', [610, 190, 150, 22], ...
        'Text', ['Lens Angle: ' num2str(initial_lens_angle) '°']);

    % Create labels for additional calculations
    calculations_panel = uipanel(f, 'Position', [50, 225, 700, 75], 'Title', 'Calculations');
    calculations_panel.FontSize = 10;
    calculations_panel.TitlePosition = 'centertop';

    object_distance_text = uilabel(calculations_panel, ...
        'Position', [10, 35, 300, 15], ...
        'Text', '• Object Distance: N/A cm', ...
        'FontSize', 10);
    image_distance_text = uilabel(calculations_panel, ...
        'Position', [10, 20, 300, 15], ...
        'Text', '• Image Distance: N/A cm', ...
        'FontSize', 10);
    magnification_text = uilabel(calculations_panel, ...
        'Position', [10, 5, 300, 15], ...
        'Text', '• Magnification: N/A', ...
        'FontSize', 10);
    power_text = uilabel(calculations_panel, ...
        'Position', [350, 35, 300, 15], ...
        'Text', '• Power: N/A D', ...
        'FontSize', 10);

    % Create an axes for plotting
    ax = uiaxes(f, 'Position', [50, 325, 700, 400]);

    % Initial plot
    plot_lens_and_rays(focal_length, 0, 0, initial_lens_angle);

    function update_plot(~, ~)
        focal_length = round(focal_slider.Value);
        lens_position = round(position_slider.Value);
        lens_vertical_position = round(vertical_position_slider.Value);
        lens_angle = round(lens_angle_slider.Value);
        focal_length_text.Text = ['Focal Length: ' num2str(focal_length) ' cm'];
        position_text.Text = ['Lens Position: ' num2str(lens_position) ' cm'];
        vertical_position_text.Text = ['Vertical Position: ' num2str(lens_vertical_position) ' cm'];
        lens_angle_text.Text = ['Lens Angle: ' num2str(lens_angle) '°'];
        plot_lens_and_rays(focal_length, lens_position, lens_vertical_position, lens_angle);

        % Perform additional calculations
        object_distance = 2 * focal_length; % Example object distance
        image_distance = 1 / (1 / focal_length - 1 / object_distance); % Thin lens equation
        magnification = -image_distance / object_distance; % Magnification
        power = 1 / (focal_length / 100); % Power in diopters

        % Update labels with calculations
        object_distance_text.Text = ['• Object Distance: ' num2str(object_distance, '%.2f') ' cm'];
        image_distance_text.Text = ['• Image Distance: ' num2str(image_distance, '%.2f') ' cm'];
        magnification_text.Text = ['• Magnification: ' num2str(magnification, '%.2f')];
        power_text.Text = ['• Power: ' num2str(power, '%.2f') ' D'];
    end

    function plot_lens_and_rays(focal_length, lens_position, lens_vertical_position, lens_angle)
        cla(ax);
        hold(ax, 'on');
        axis(ax, 'equal');

        theta = linspace(0, 2*pi, 100);
        lens_x = lens_horizontal_radius * cos(theta);
        lens_y = lens_vertical_radius * sin(theta) + lens_vertical_position;
        x_lens = lens_position;
        x_focal = focal_length + lens_position;
        rays_y = linspace(-ray_spacing*(num_rays-1)/2, ray_spacing*(num_rays-1)/2, num_rays);

        % Plot the lens with angle
        lens_angle_rad = deg2rad(lens_angle);
        R = [cos(lens_angle_rad) -sin(lens_angle_rad); sin(lens_angle_rad) cos(lens_angle_rad)];
        rotated_lens = R * [lens_x; lens_y];
        plot(ax, rotated_lens(1,:) + x_lens, rotated_lens(2,:), 'k', 'LineWidth', 4);

        for i = 1:num_rays
            ray_start_y = rays_y(i);
            ray_start_x = -focal_length;
            if abs(ray_start_y - lens_vertical_position) <= lens_vertical_radius
                % Ray hits the lens
                % Calculate the angle of incidence and refraction using Snell's law
                angle_of_incidence = atan((ray_start_y - lens_vertical_position) / (x_lens + focal_length)) - lens_angle_rad;
                angle_of_refraction = asin(sin(angle_of_incidence) / (focal_length / (focal_length / 2)));
                
                % Calculate the new direction of the ray
                slope = tan(angle_of_refraction + lens_angle_rad);
                ray_end_y = lens_vertical_position - slope * (x_focal - x_lens);
                plot(ax, [ray_start_x x_lens], [ray_start_y ray_start_y], 'r');
                plot(ax, [x_lens x_focal], [ray_start_y ray_end_y], 'r');
            else
                % Ray does not hit the lens
                plot(ax, [ray_start_x x_focal], [ray_start_y ray_start_y], 'r');
            end
        end
        
        xlim(ax, [-focal_length - 10 focal_length + 10]);
        ylim(ax, [-lens_vertical_radius-50 lens_vertical_radius+50]);
        ax.XTick = [];
        ax.YTick = [];
        title(ax, 'Enhanced Optics Simulation: Light Rays through a Convex Lens (in cm)');
    end
end
