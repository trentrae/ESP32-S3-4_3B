# Contributing to ESPHome Rental Display

Thank you for your interest in contributing! This project welcomes contributions from everyone.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Screenshots if applicable
- ESPHome version and hardware info

### Suggesting Features

Feature requests are welcome! Please:
- Check existing issues first
- Describe the use case clearly
- Explain why it would benefit users

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Test thoroughly on hardware
5. Commit with clear messages
6. Push to your fork
7. Open a Pull Request

### Code Style

- Use 2-space indentation for YAML files
- Keep lines under 100 characters when possible
- Comment complex logic
- Follow existing naming conventions
- Test all changes on actual hardware

### Adding New Pages

When adding new pages:
1. Create page YAML in `layouts/pages/`
2. Add sensors to `common.yaml`
3. Add update intervals to `update_intervals.yaml`
4. Update navigation in all pages
5. Add documentation to README
6. Include screenshots

### Adding New Entities

Document the process:
1. Add to `substitutions.yaml`
2. Add sensor to `common.yaml`
3. Create UI widget
4. Add update interval
5. Test thoroughly

## Testing

Before submitting:
- [ ] Code compiles without errors
- [ ] Tested on actual hardware
- [ ] All pages navigate correctly
- [ ] Sensors update in real-time
- [ ] Touch interactions work
- [ ] No console errors

## Questions?

Open a discussion in the GitHub Discussions tab!
